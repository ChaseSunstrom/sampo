# Sampo recovery report · December 14–22, 2026 UTC

## December 22 at 12:15 UTC · Worker recovery

### Worker process counts

**All three Sampo workers answered with zero zombies at 12:15:04
UTC.** At 11:47 UTC they held 5,842 exited children under PID 1.
The integration lead started rolling out worker revision 5 at
11:55 UTC. Python now waits for exited children in place of
`sleep`. Each worker has a limit of 4,096 processes.

| Worker | Process slots in use before / after | Unreaped children before / after |
|---|---:|---:|
| node0 | 3,157 / 3 | 3,154 / 0 |
| node1 | 74 / 3 | 71 / 0 |
| node2 | 2,620 / 3 | 2,617 / 0 |

The counts include the check itself. Only 81 of the unreaped
processes started within the third diagnostic. No worker reported
hitting its process limit. Replacement also reset the counters.
Recheck after a full run to test continued cleanup. These remote
observations cannot explain the local PC restart. The measurements
are in the private coordination notes and
`coord/offline-128/routing-1428/check1433.json`.

Live remained at `1312dfac16` while staging advanced through
`e03a839b48`. A full release verdict is pending. The latest
[delivery comparison](docs/BASELINE.md) covers two days before
release. Neither post-release throughput nor token cost per
verified task has been established.

## December 22 at 11:52 UTC · Which remote jobs ran twice

**401 of 10,327 jobs (3.88%) failed on a remote worker and ran
locally.** Of these, 165 also failed here. The other 236 exited
successfully here, including one partial result. These are test jobs
in the third diagnostic on `b48a79d6f3`. They span 318 of 6,648
test classes. They count for zero task deliveries.

| Worker | Dispatches | Nonzero replies | First exception was an assertion | Subprocess timeout | Missing file | Attribute error |
|---|---:|---:|---:|---:|---:|---:|
| node0 | 4,492 | 222 | 182 | 1 | 9 | 9 |
| node1 | 1,062 | 61 | 39 | 17 | 1 | 0 |
| node2 | 2,055 | 119 | 90 | 9 | 3 | 2 |
| Total | 7,609 | 402 | 311 | 27 | 13 | 11 |

The four exception columns cover the most frequent types. A job
that failed remotely twice accounts for the extra reply. The worker
summary counts dispatches including lost jobs and some refusals.
A tally of diagnostic lines misses ordinary passes and counts a
local success again. The first two runs had 1,180 of 7,133 and
788 of 5,227 nonzero replies. The selections and trees changed.

The third run accounts for all 7,609 dispatches. There were 7,040
remote results, 402 nonzero replies, 157 jobs needing a private
home, seven losses and three receipt problems. Across 3,291 local
attempts, class records account for 12,026.88 CPU seconds. Of the
318 classes with failed remote jobs, 306 had as many local attempts
as distinct failed jobs. Those classes used 2,330.59 CPU seconds.
All 318 used 2,823.25 seconds including other local work. Neither
figure measures recoverable time. Some reruns caught real failures.

The three costliest local classes were `test_live_page.Page` at
486.56 CPU seconds, `test_lanes.Lanes` at 347.56 and
`test_code_worker.Worker` at 233.11. The lane class alone started
Git 12,925 times. Each of its 269 cases prepares an extra worktree.
Only 26 cases reference the fixture through an explicit attribute
in the test or a helper. Check for implicit dependencies on branch
and worktree listings before changing setup. The private evidence
is in `costs-1432/summary.json`, `costs-1432/third.tsv` and
`profile-1397-results/lane1434` under `coord/offline-128`.

At 11:52 UTC, 282 distinct jobs still had remote traces matching
the run window and printed failure. Of those, 172 exited zero
locally. The following groups are disjoint within that sample.

| Locally successful jobs | Count | Remote test seconds | Next check |
|---|---:|---:|---|
| Subprocess timeout | 26 | 3,585 | Compare four and six slots on node1, keeping deadlines fixed. |
| Explicit missing Bubblewrap | 31 | 815 | Place the affected checks on a host with a working sandbox. |
| Missing file | 5 | 40 | Trace the producer of each absent output. |
| Unexpected tmux diagnosis | 14 | 21 | Compare the command environment with a controlled fixture. |
| Other pilot checks | 27 | 274 | Trace why the expected review did not launch. |
| Other failures | 69 | 1,192 | Reproduce individual failures before grouping causes. |

The workers reported 74,142 aggregate seconds over 5,149 elapsed
seconds. At this average concurrency, the first two groups represent
about 4.15 and 0.94 minutes of work respectively. Actual time saved
depends on overlap, required tests and the local queue. Increasing
deadlines could make the run longer. None of the three workers
reported Bubblewrap. In contrast, the missing project directory
attribute at log line 813 also failed locally at 9380. Staging
`f6ffbdac64` includes a fixture repair.

The worker comparison above covers the run before the
[worker replacement](#worker-process-counts).

The source is `night/fleet/RUN-full-third.log` under the local
Claude operations cache, especially lines 39, 405, 741, 813, 932,
1,094 and 9,380, plus `record-third.json`. See the private
`coord/offline-128/routing-1428/at1152` tables for the matched
jobs. For the dispatch decision see `plugin/tests/run.py` lines
5022–5026 and 5205–5207 at the diagnostic revision.

### Focused fixes awaiting integration

* Replacing a worker copy can now retain valid in-memory placement
  decisions if saving them failed. Three new failures reproduced
  before the fix and 40 checks passed afterward. Separate runs with
  read-only state still cannot share new decisions.
* A mixed tool result and user prompt no longer combines separate
  investigations in the cost report. Ten checks passed.
* In an isolated replay of 838 distinct diagnostic job names on the
  `851f963880` fixture, indexing private-folder requirements once
  per module reduced file opens from 838 to 271 and bytes read from
  153,059,291 to 15,522,680. All answers matched. One CPU sample
  fell from 1.2716 to 0.2114 seconds. Six focused checks passed.
  This measures only placement lookups.

The [decision log](DECISIONS.md) records rollback for these changes.
The complete release check and the unattended trial remain open.

## December 22 at 11:24 UTC · Delivery while release is pending

**Ten verified deliveries in the latest day put Sampo at 2% of
the 500-per-day goal.** The 11 workers launched in that day
account for none. Six of nine observed worker runs timed out.
The other two launches lack an observed runtime at the cutoff.

| Live measure in the preceding 24 hours | Dec 21 | Dec 22 |
|---|---:|---:|
| Verified deliveries / unique closes | 28 / 29 | 10 / 24 |
| Timed tool steps p50 / p95 in ms | 22 / 8,289 | 332 / 2,933 |
| Failed timed steps | 23 / 2,921 (0.79%) | 1,325 / 167,560 (0.79%) |
| Worker retries / launches | 0 / 0 (undefined) | 0 / 11 (0%) |
| Recorded stalls / observed timeouts | 0 / 0 | 0 / 6 |
| Tokens per verified delivery | Unknown | Unknown |

Both days precede release. The latest window includes supervised
work and a scheduling hold. The drop in tool p95 cannot establish
a gain from the staged software. During the last 119 minutes the
logs recorded 12,732 timed steps and no launches or closes.
[Measurement details](docs/BASELINE.md) give the counts and scope.

Three diagnostics found 64 jobs that failed on the same worker with
the same printed failure each time. Of those, 25 passed on local
retry in every run. All 25 were assigned to `node0`. Only eight
still have identical test module content across all three diagnostics
and staging `088c992596`. Compare the worker environments before
the next routing decision. A local retry alone cannot prove why the
remote check failed. That comparison left worker settings unchanged.

The live branch is still `1312dfac16`. The scope and skill repairs
reached staging. The parser repair joined them in `2e95dd9e72`.
Release still requires a complete verdict against the merged tree
and review of each return.

## December 22 at 11:17 UTC · What the combined branches cover

Patches 1400 and 1409 reached staging as `2939a0b55a` and
`9f38d7a51e`. Revert the second before the first if necessary.
Staging `79166e7ba1` still needs the combined run.

The separate second-wave branch at `a6e1b49000` contained 14
returned batches with 460 assignments. Of the 2,047 test citations,
795 still matched their source files and 1,250 referred to changed
files. The two remaining methods for T-12824 are defined in
`scripts/test_sampo_test_audit.py`, outside the main plugin suite.
The four previously missing names for T-13981, T-13242, T-6717 and
T-6921 now resolve in the plugin suite on that tree. Verify that the
runner selects the intended checks and that they pass before
counting delivery. The inventory is
`coord/offline-128/w2-merged-1414.tsv`.

Matching command counts can hide omissions. T-6790 had eight
commands for eight criteria. One omitted three required suites and
named a missing module. T-13162 checked a linked playbook in place
of the skill named by its first criterion. The new check failed
when just the relevant skill instruction was removed. All eight
skill checks passed with it present. These were isolated replays.

For T-8662, four parser refusals lacked a next command and an
invalid action under `board panel` suggested the nonexistent
`sampo board list`. Patch 1417 uses help for the registered
subcommand and checks each invocation separately. Fourteen
focused checks passed on the private branch based on `851f963880`.
Revert the patch to restore the previous parser messages.

## December 22 at 11:07 UTC · Release checks still failing

**291 classes failed the third diagnostic.** The runner reached all
scheduled jobs in 85 minutes 49 seconds. It still reported partial
results and the checkout changed. Neither diagnostic cleared release.
The live head at this checkpoint remains `1312dfac16`. The latest
[day measured before release](docs/BASELINE.md) had 12 verified
deliveries. There is no post-release day to compare yet.

A passing push test could write `risk.json` in the suite directory.
Adding just that file to the initial index reproduces the final tree
identifier. With the fixture change in `dc19e4bbf7`, the same test
passed and wrote once to temporary storage. This explains the tree
difference. The causes of the failed classes are separate.

| Repair | Isolated checks | Reversal |
|---|---:|---|
| Staged `a237ccec89` applies preflight waivers before splitting display text | 4 passed | Revert the commit and recheck multi-column refusals |
| 1400 and 1409 check scope against the reviewed tree and exclude tests inherited from trunk | 29 then 10 passed | Revert 1409 before 1400 and require explicit scope review |
| 1399 reports the actual task state on a commit failure | 5 passed | Revert the message change and inspect the brief for status |
| 1402 attributes a settled result to the builder only on matching change and verification evidence | 4 passed | Revert to attributing the outcome to the closer |
| 1405 keeps a checked build in its lane while focus moves | 8 passed with 1402 | Revert before 1402 to restore strong-only preservation |

Numbers without a commit hash identify private patch series pending
integration checks. The counts overlap. None is a daily task count.
Revert on a repair branch and rerun the affected checks on the
combined tree. The routing change has no measured cost benefit yet.

At 11:07:17 UTC the second wave had 498 of 544 reports with staging
at `2a8bcf98ca`. Builders reported 263 built, 172 already present,
56 left, six unnecessary and one declined. The 46 missing reports
include 151 of the 1,060 folded requests. All 909 other folded
IDs have entries to read. Each still needs a check against its
own requirement. The inventory is `coord/offline-128/w2-1413.tsv`.

The next milestones are a clean combined check with per-request
backlog review, one independently verified worker return with usage,
then a supervised start of the unattended 24-hour trial. The
[remaining checks](GAPS.md) describe the release conditions.

## December 22 at 10:15 UTC · Staging checkpoint

**The three commands in the four-lane fixture started Git 79 times,
down from 214.** That saves 135 process starts (63.1%). The count
measures a fixed workload. Daily delivery after release is still
unknown. The live checkout remains at `1312dfac16`.

| Direct Git processes | Earlier build | With linked checkout reuse | With one reviewed tree |
|---|---:|---:|---:|
| Select next task | 21 | 21 | 21 |
| Preview finish without an audit | 101 | 24 | 24 |
| Accept a lane with both audits | 92 | 38 | 34 |
| Total | 214 | 83 | 79 |

The preview still refused a missing audit in every run. The accepted
lane still requested one check. The [baseline](docs/BASELINE.md)
identifies the inputs and repetitions.

| Staging change through `c11fa62247` | Focused checks | Effect of reverting the change |
|---|---:|---|
| `58cc93e427` reuses the audited tree and checks again after criteria | 9 passed | Reopens the risk of reviewing different versions during acceptance |
| `db60714da5` defers automatic starts during recent project activity | 147 passed | A watchdog can start competing work while a lead is active |
| `c11fa62247` preserves a verified build when focus moves | 4 passed | The next task in the lane can put the first back into the queue |

These checks ran on private branches. Revert the corresponding
change on a repair branch and rerun its checks and the combined
suite. Reverting the linked checkout optimization also requires
checking dependent changes in the F1-02 series.

**Open release checks.** A first edit can pass its tests while HEAD
still matches trunk. The old close published `task_done` before the
commit. The proposed gate passed five isolated checks. Integrate it
with the updated lane expectations after independent review. Require
a fresh result on the final combined tree, including backlog changes.
Do not credit a reported build as a verified delivery.

## December 22 at 09:25 UTC · The hourly verification loop

**Twelve verified deliveries in the latest day is 2.4% of the
500-per-day target.** None came from the 11 workers launched in
that window. Before release, the next useful result is one
independently verified worker return with its usage attached.

| Live measure, 24 hours ending at 09:25 UTC | Dec 21 | Dec 22 |
|---|---:|---:|
| Verified deliveries / closes | 29 / 31 | 12 / 26 |
| Tool step p50 / p95 in ms | 28 / 10,736 | 350 / 2,644 |
| Failed steps / all timed steps | 30 / 2,896 (1.04%) | 1,204 / 155,043 (0.78%) |
| Worker retries / launches | 0 / 0 (undefined) | 0 / 11 (0%) |
| Recorded stalls / worker timeouts | 0 / 0 | 0 / 6 |
| Tokens per verified delivery | Unknown | Unknown |

These adjacent windows describe live Sampo through `1312dfac16`.
Both precede release of the fixes. The [baseline](docs/BASELINE.md)
gives the event definitions and queue counts. The lower p95 coincided
with a different workload. It cannot establish a speedup.

**Main recovery finding.** The hourly scheduler counted 497 quick
merges as pending even though the last green commit covered all of
them. Five rounds of repository tests used 13,838 recorded CPU
seconds. The final two rounds alone used 4,604 CPU seconds, about
92% of the two hourly jobs' combined CPU time. On that graph,
the corrected eligibility calculation leaves zero. The regression
failed first and 13 focused tests passed. The change is in staging
at `c25bf86332`. Realized savings are unknown.

**Quality check.** Reviewers judged 11 of 36 selected second-wave
returns whole. The 544 assignments include 196 consolidations of
1,060 older requests. Review each original requirement before
accepting a combined task. The sample is selective.

**Release state.** The second diagnostic ended with 555 failing
classes and 2,936 entries unrun at the deadline. The third began
at 09:00:52 UTC on `b48a79d6f3`. Subsequent repairs need their own
combined check. The live nightly verification was interrupted during
recovery, so there is no nightly verdict. Its timers remain stopped.
See [decisions and reversal](DECISIONS.md), [open checks](GAPS.md)
and the [next three milestones](docs/ROADMAP.md).

## December 22 at 04:30 UTC · Verification still limits delivery

Sampo verified **15 of 29 closes** in the latest 24 hours, down
from **30 of 33** in the preceding day. That is 3% of the 500-task
daily goal. Of 2,627 open items, 986 were blocked. The 377 inbox
entries overlap the queue. None of the 11 new worker launches
produced a verified delivery by the cutoff.

| Measure | Earlier day | Later day |
|---|---:|---:|
| Verified tasks per day | 30 | 15 |
| Step p50 / p95 in ms | 42 / 24,922 | 411 / 2,359 |
| Failed steps | 20 / 2,240 (0.89%) | 958 / 122,142 (0.78%) |
| Worker retries / launches | 0 / 0 (undefined) | 0 / 11 (0%) |
| Stalls / worker timeouts | 0 / 0 | 0 / 6 |
| Tokens per verified task | Unknown | Unknown |

Step volume grew about 55 times. The shorter p95 and longer
median reflect different mixes of calls. The [measurement
notes](docs/BASELINE.md) explain the missing usage links. These
observations precede the fixes below. The change in live throughput
after release is still unknown.

### What the controlled checks established

On the same 512-call input, routine detection read 2,044
signature elements instead of 11,247,368. Retry matching used
512 ID comparisons instead of 131,328. In single synthetic CPU
measurements the respective times fell from 117.7 to 0.62 ms
and from 34.8 to 1.54 ms. The tests enforce operation counts
and compare the results with exhaustive enumeration.

Nine commits based on the tree of `76541fd93c` passed 142 targeted
test executions including repeated classes. A replay reproduced
all nine intermediate Git trees and the original tree on reversal.
One test caught a reviewer limit of one being read as four. A
separate test reproduced a paid review for documentation because
the parent task had changed code. Another caught binary changes
being excused when there was no test command. An offline Rust test
proved a new binary data fixture and negative controls rejected an
unread fixture and a binary source file.

### Rollback

Revert the corresponding integrated commit on a repair branch.
For a full rollback work from the bottom of the table upward.
Run the named tests after each reversal and the combined check
before integration. Keep the session ledger and test receipts.

| Change in application order | What a revert restores | Main regression check |
|---|---|---|
| Supervisor startup | Direct switch reads | `test_runner.SupervisorOffByDefault` |
| Child test environment | Inheritance of 16 settings | `test_run.EnvClassified` |
| Session observations | Cross-folder sweep and automatic filing | `test_mine.AutomaticMining` |
| Repeated call detection | Exhaustive enumeration and linear ID searches | `test_mine.RoutineAnalysis` |
| Pool capacity | Old returns can release a live worker | `test_lanes.BuilderLaunchSlots` |
| Stacked review | Parent file names reach child reviews | `test_lanepilot.StackedReview` |
| Closed-task edits | Every edited line can block correction | `test_lanepilot_fix.ClosedBlame` |
| Binary fixtures | Text-only proof and missing-runner exemption | `test_hunks.BinaryFixtures` |
| Effective operator settings | Direct reads after environment normalization | `test_pilotsig.ReviewCap` |

### Next three milestones

1. Run the integrated suite and reconcile failures by exact tree.
   No known failure on the precise trunk tree could be substantiated
   from the 118 recent receipts reviewed. Investigate every failure.
2. Verify one worker return with acceptance criteria, separate checks
   and linked usage. Replay the six timeouts without reopening or
   duplicating completed work.
3. After the release checks and restart, observe a Sampo-only day.
   Count distinct verified deliveries, repeat failures, stalls and
   cost with matched usage. The 500-per-day goal remains unproven.

## December 22 at 03:18 UTC · Delivery and staging

**17 tasks verified in 24 hours, down from 28.** This is 3.4% of
the 500-task goal. Both days had 31 closes. Verification covered
54.8% of them in the later window versus 90.3% earlier. The
controlled fixes described below have reached private or staged
trees. These two live days do not measure their effect.

| Metric | Earlier day | Later day |
|---|---:|---:|
| Verified deliveries | 28 | 17 |
| Step p50 / p95 in ms | 42 / 25,147 | 409 / 2,314 |
| Tokens per verified task | unknown | unknown |
| Failed tool steps | 19 / 2,206 | 862 / 104,468 |
| Worker retries per launch | undefined (0 / 0) | 0 / 11 |
| Stall events / worker timeouts | 0 / 0 | 0 / 6 |

Tool volume rose 47.4 times. The mix of calls changed, so a
90.8% shorter p95 cannot establish a system speedup. The median
rose nearly tenfold. None of the 11 worker launches in the newer
window produced a verified task. No verified IDs in either window
had linked usage. The newer day's failed steps cost 9,455 summed
seconds including 4,601 for exit 143. Those times overlap and
the exit code alone cannot identify who stopped a process.
[Measurements and reproduction](docs/BASELINE.md) include the
separate static scan and [the held work](docs/LANE_REVIEW.md).

### Verified changes and rollback

On the original 644 held tasks, the corrected scan found test
leads for 501 versus 20. After checking ownership and sampling a
later queue against `fd63d53f3b`, 486 of 734 tasks have leads.
Those figures refer to different populations. No task was closed
by discovery. Revert the relevant receiving commit on a repair
branch, rerun its tests and validate the resulting integration tree.
Revert later changes to a shared mechanism first.

| Change | Verification | Effect of rollback |
|---|---|---|
| Staging `7df870f8e2`, `17214ddcbb`, `dfd5e6146e` | Pilot protocol and loaded cleanup cases | Restores the older assumptions about pipes, events and timeouts |
| `8a6b36a525` | Busy quarantine asks for one second once instead of 120 seconds twice | Restores the second ledger wait |
| `13725b0f2b`, `7bb04d809a` | Three additional reds fixed, eight checks passed | Restores extra attempts during usage holds or indefinite waits after reset |
| `b44e6018d3` and staging report | 71 scanner checks, 158 script cases including a separate history run, then 77 ownership checks | Remove the staging view before restoring the old aggregate cutoff |
| T-14054 | Three races reproduced, 12 checks passed with two fixture subprocess warnings | Busy reviews can relay earlier requests again |
| T-12606 | Late lease reproduced, four checks passed | Contention can count as an exception |
| Review return types | Three failing mocks corrected, four checks passed | Restores a list where the test needs a failure map |
| Train fixture | Eight checks, including missing, stale and failed checks | An accepted-only fixture cannot exercise the manual train |

The six timed-out tasks were checked in two groups on an isolated
copy of `fd63d53f3b` with pending patches. For T-10325, T-10328,
T-10331 and T-10333, all 80 selected card and example tests
passed. For T-10339 and T-10341, 78 of 80 passed initially. The
two failures were a stale mock return type and the train fixture.
Both passed targeted reruns. We have no new unattended result
for those tasks. A passing fixture does not meet the outstanding
800-match requirement for T-10325.

### Next three milestones

1. Verify the full combined release, including failed classes and
   retained checkout ownership. Keep the release pending while
   a check is unresolved.
2. Reconcile the open briefs, recover acceptance checks where
   missing and deliver one recovered worker result with complete
   test and usage evidence.
3. Measure an authorized uninterrupted day, with no false closes,
   fourth identical attempts or hidden worker timeouts. Compare
   cost only when both groups have complete metering.

## December 22 · Planner, builder and merge checks

Claude integrated series 995, 994 and 997 on staging through
`222420f8cf`. Five commits passed their focused checks and applied
and reversed in a private index before integration. Trunk stayed
at `e318040c57` during the [queue reading](docs/LANE_REVIEW.md#staging-holds-at-023521-utc).
The 551 staging holds are still open. The last 24-hour observation
showed 18 verified tasks. No new unattended day has demonstrated
the 500-per-day target or a cost reduction.

[Paired results](docs/BASELINE.md#december-22--planning-and-train-measurements)
show 96.0% fewer repeated planner checks and an 89.6% shorter
16-park fixture. The checkout and known-failure records must still
agree at the moment of each write. Reoffering a lane earns no
verification credit.

### Checks and rollback

Revert on a repair branch, rerun the affected group and validate
the combined tree before release. The groups below overlap.

| Change | Focused checks | Effect of reverting |
|---|---:|---|
| `a86176e2ed` shared planner cooldown | 16 | Rechecks paid limits on every pass |
| `2dbfa679e3` direct readers before deferral | 9 | Allows a missing reader to be left to a log |
| `2231284146` batched park lookup | 15 | Restores repeated lookups and stale write risk |
| `6192e55dd3` missing-folder builder liveness | 12 | Can undercount builders after clock skew |
| `222420f8cf` ownership audit | 8 | Restores two false positives on task edits |

The follow-up pilot tests exercise interrupted worker cleanup and
the required probe decision when a timing sample is present.
The full pilot module reported 196 passing tests across 31 classes.
Its outer monitor ended early. A separate seven-test run confirmed
the changed cases with a clean exit. The next two repairs limit
the quarantine ledger wait and persist review reset times. A
quarantine timeout reports a missed filing and keeps the skipped
verdict. A later quarantine can file the task. With no known reset
a capped review can probe once after five minutes. In the direct
review fixture it made no further call over 289 polls and one
manual retry before that boundary.

Undo the two test commits independently if their contracts change.
Reverting the ledger change restores the double wait. Reverting
the review change restores the risk of a premature retry or an
indefinite wait at an unchanged commit. Keep the destination release
check, one traced delivery with usage attribution and a monitored
24-hour run as the next three milestones.

## December 22 at 02:01 UTC · Recovery checkpoint

Trunk was `e318040c57`. Staging was `309786095f`. The integration
owner has the next three tested changes. The full release test and
a controlled 24-hour run are still pending. The last two observed
days below predate these changes.

The [queue check](docs/LANE_REVIEW.md#staging-holds-at-020107-utc)
found 334 staging holds among 582 blocked tasks. Only a reviewed
result on the destination with passing acceptance checks can earn
delivery credit. Keep partial work open.

During a slowdown at 01:47:11 UTC, 33 of 46 Python processes with
Sampo working directories were waiting in uninterruptible sleep.
Linux reported 38.61% full I/O pressure over ten seconds and 45 GiB
available memory. The integration lead reported six simultaneous build
copies and limited subsequent copies to two, deferring under pressure.
This observation cannot identify the earlier reboot's cause.

### Test evidence and reversal

Receipts are under `offline-128`. These groups overlap. Each series
has a mailbox and a checksummed order file. Revert individual changes
on a repair branch, latest dependency first, then rerun the listed
group and the destination release checks.

- Series 967 passed 65 checks. Staging through `a6926befc4` carries
  the module index, aliases and refreshed evaluation rules. Revert
  matching aliases and docs with their modules and prompts with their rule.
- Series 973 passed 68 checks. Staging through `9029dda4d1` checks
  recent project tool activity and the installed timer before night
  work, keeps filename hints out of the inbox, and checks all 20 split
  procedures. Reverting the first two restores prompt-only scheduling
  and speculative task filing. Old readers ignore the new hints.
- Series 976 and 977 passed 33 checks together on the private branch.
  A literal shell exit status reaches the proof command's failure path.
  Data checks confirm query-only mode after import. Reverting restores
  the earlier command classification or the original SQLite operation
  allowlist alone, respectively.
- Series 978 passed 32 checks with both preceding patches, including
  the recorded worker PID, sibling survival and cleanup on timeout.
  Linux uses an extra supervisor per run and needs procfs and child
  subreaper support. Other platforms remain untested. Do not revert
  during a run. Reversion brings back cleanup across the pilot's children.
  Check unresolved claims individually before another attempt.

The three pending mailboxes applied and reversed cleanly on
`94ca3dab94` in `replay-981`. No task or grant was changed by
these tests. The next steps remain the destination check, one resumed
delivery with matched usage, then the authorized unattended day.

## December 22 at 01:30 UTC · Two local speedups, release still pending

Builder lesson selection used **81.8% less CPU** and a repeated worker
tree check used **68.3% less CPU** on paired fixtures. The first lookup
can miss archive-only matches. A cold worker cache costs more. See the
[paired measurements](docs/BASELINE.md#paired-local-checks) and
[queue reconciliation](docs/LANE_REVIEW.md#queue-snapshot-at-012936-utc).
The daily figures below remain the latest observed baseline. No controlled
post-release day has run.

Staging through 271c2dd7b5 recorded delivery only after a matching lane
brief reached its worktree. It capped lessons at three and restored a
45-minute wait before retrying a review exception. A third identical
exception escalates once. A test now reaches this through the sweep.
A missing optional Gitleaks installation selects Sampo's commit scanner
and announces the engine. A broken installed scanner or missing required
scanner still holds the lane. Their pattern coverage differs.

The repair branch based on c9fe63f30f adds bounded lookups and worker
digest reuse. Its combined 50 checks passed. Another 52 model-routing
and observer checks passed on 271c2dd7b5. No live grant, service restart
or remote worker test was performed in these checks. The full destination
check and measured unattended session remain open.

To roll back, revert the affected commit on a repair branch and rerun its
checks. Reverse dependent commits in order within each series. Reverting
the worker cache restores full local reads. Reverting the shortlist restores
full recall. Reverting the scan change requires Gitleaks on all machines.
Reverting the cooldown restores the one-failure hold. Reverting delivery
accounting restores preview counts, so keep the measurement windows
separate. The local scratch cleanup reclaimed 42.60 GiB while retaining
branch tips and archives. Restore instructions are in
`cleanup-930-results/README.md` in the [evidence directory](docs/BASELINE.md).

## December 22 · Verified throughput fell 40% across the two observed days

| 24 hours ending at 00:22 UTC | Dec 21 | Dec 22 |
|---|---:|---:|
| Verified unique tasks / closed | 30 / 33 | 18 / 32 |
| All timed tool steps, including failures | 1,953 | 46,574 |
| Step p50 / p95 in ms | 38 / 28,976 | 257 / 1,372 |
| Failed steps | 19 (0.97%) | 470 (1.01%) |
| Worker retries / launches | 0 / 0 (undefined) | 0 / 11 (0%) |
| Recorded stalled tasks / worker timeouts | 0 / 0 | 0 / 6 |
| Tokens per verified task | unknown | unknown |

These windows precede any controlled restart. The newer day reached
3.6% of the 500 target. All 11 new worker launches lacked a verified
delivery in that window. Six timeouts consumed 6.02 worker-hours and
31,964,888 recorded tokens, including 30,957,269 cache reads. The share
of lookup calls rose from 34.7% to 85.6%, changing the latency mix.
See [measurement and coverage](docs/BASELINE.md) and [remaining work](docs/LANE_REVIEW.md).

The unchanged-task regression now needs two worker launches instead of
three, a 33% reduction for that case. All three failures stay on file.
Edited trees still exercise three post-work failures. Recovery after
a lost receipt starts no extra check. The seven repairs through staging
3364563073 passed 127 tests before the M-1 combination. On that staging
tree one of 150 checks failed because the new lens command was missing
from the guide. The first fix missed a table count. The revised entry passed 44 related checks. Trunk was
e318040c57 at observation. A full release check remains outstanding.

**Next three milestones** are to verify the exact integrated train,
prove one resumed delivery with a usage match, then observe 24 hours
of authorized Sampo-only operation with zero false closes. Keep the
runner held while repairs and release checks remain open.

**Rollback** one change at a time on a repair branch with `git revert`
using the receiving commit IDs. Undo 3364563073 then a031bc76ea to
restore the prior retry behavior. For the fixture, scout label,
branch counts, test environment or import, revert ebcd9f0ed7,
72113eeae6, 90601fcef4, 217b2cac80 or 7e6a543fda respectively.
Revert the 928 index change with the lens feature. Retest each affected class. Keep
the original briefs, checks and audit trail.

## December 21 at 23:55 UTC · One cheaper check and an interrupted release

On the same Sampo data, the repeated check for completed work missing
from trunk took 78.9 ms instead of 107.3 ms at the median. Python CPU
time fell from 42.43 to 26.27 ms. All 96 probes agreed on zero confirmed
cases and 27 unknown. This saves 28.4 ms per warm poll. The delivery
rate below is still the latest measured result. See docs/BASELINE.md
for the sample and controls.

At 23:45 UTC the stable inventory had 3,659 open briefs, including
877 main queue entries and 863 visible inbox items. Only 341 and 10
respectively had complete recorded checks and no recorded waits.
These still need review and execution. The 176 conventional unmerged
task refs include 66 without returns and 46 with requested changes.
Review the linked rows in the private inventory-885-results directory.
Do not sum task and ref counts.

The native check on 531da43746 ended with SIGTERM after 3,839 s.
Some classes never started. The final progress line cannot certify
this run. LooksRefresh also failed when an intentional machine lookup
error met a helper requiring normal readiness. Recheck the failure and
the next successful page with the corrected helper. The newer candidate
377bc09c62 matches the expected tree b9fd74a58cac after 80 more patches.
A full check must pass on the actual integration tree before release.

Revert the archive optimization to restore the old directory scan.
The separate fixture change closes open files and can be reverted
independently. Neither change needs a data migration.

## December 21 at 23:32 UTC · The verification backlog grew

| Two 24-hour windows ending at 23:32 UTC | December 20 | December 21 |
|---|---:|---:|
| Verified tasks / distinct closes | 28 / 31 | 19 / 34 |
| Automatic launches / verified among launches | 0 / 0 | 11 / 0 |
| All timed tool calls, p50 / p95 in ms | 43 / 33,756 | 88 / 4,698 |
| Failed or refused timed calls / total | 18 / 1,781 (1.01%) | 206 / 10,567 (1.95%) |
| Scheduler readmissions / launches | 0 / 0, undefined | 0 / 11 (0%) |
| Recorded stalls / worker timeouts | 0 / 0 | 0 / 6 |
| Linked tokens per verified task | Unknown | Unknown |

This is the shared build a315b0e11a, before this private batch.
Verified throughput fell 32.1% to 3.8% of the 500 target. Median tool
latency more than doubled. Tool p95 fell 86.1% with a different workload.
Neither change demonstrates a release effect. The sample now includes
failed calls. See the [baseline](docs/BASELINE.md) for the comparable
older definition, inputs, output, cache costs and coverage. Three of
nine workers exited successfully but remained blocked. The six timeouts
cost 6.02 worker-hours. Nothing from those 11 launches earned delivery
credit by this cutoff.

### Tested recovery changes awaiting integration

| Work | Measured result or limit | Undo on a checked branch |
|---|---|---|
| Builder recovery | Previously the runner offered a fourth attempt after three identical stops. The new test verifies zero further launches and a recorded replan. Both worker routes now receive the actual limit. The six real timeouts occurred on six separate tasks. | Revert the exit-format fixture, budget guidance and stop-handling commits in reverse receiving order. Keep existing holds. |
| T-10333 symbol references | The checker now rejects duplicate and relabeled rows. The scoped replay found 7,307 opportunities among 78,139 commands, 3,977 unique to this card among five. Lexical matches can include comments and imports. Live savings are unknown. | Revert the card with its registry and agent references. |
| T-10339 build and delivery | The canonical lane status remains verifying with a built phase. A real fixture produced one close after landing. A 1,000-branch fixture checked eight new tips per poll. Partial measurements are withheld from the weekly count. | Revert the counter and built-phase commits. Ignore any old diagnostic file. Never reopen or close tasks by replaying a status summary. |
| T-10341 verdict reuse | With 2,210 inserts the old cache evicted a still-open review. The new ranking keeps open work ahead of closed history. Capacity is still 2,000 and the expiry is 14 days. Diagnostics identify differing fields. No bound guarantees preservation of every entry. | Revert the diagnostic commit followed by the ranking commit. Old readers ignore optional fields. |
| Step reporting | The new all_tools series includes the 133 timed failures missing from the later window's original latency series. | Revert the flow-report commit to remove the extra output. |

The [diagnosis](docs/DIAGNOSIS.md) separates measured waits from inferred
causes. The [lane review](docs/LANE_REVIEW.md) lists the remaining checks.
Roll back by reverting the receiving commits on a separate branch, rerun
the listed regression suites and check the resulting destination tree.
For the independent private test copies, the three verified reductions
recovered 8,324,952,064 bytes. The restoration manifest is in each of
`compact-856-results`, `cleanup-864-results` and `cleanup-877-results`.
No personal data or original branch was removed.

### Next three milestones

1. Land the release candidate only after its full native check and review.
   Check later patches on the exact combined tree, including the four
   Factory performance changes after their appearance dependency lands.
2. Complete one recovered task through a real review and integration,
   with linked usage, no duplicate credit and a durable restart test.
3. Measure one uninterrupted Sampo-only day against 19 verified deliveries
   and the 500 goal. Stop new admissions on repeated failures, pressure
   or a false close. No autonomous throughput increase has been established.

## December 21 at 23:00 UTC · Delivery is still constrained by verification

| Two 24-hour windows ending at 23:00 UTC | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified deliveries / distinct closes | 29 / 33 | 20 / 35 |
| Automatic launches / verified from those launches | 0 / 0 | 9 / 0 |
| Tool step p50 / p95 in milliseconds | 44 / 30,991 | 36 / 11,361 |
| Timed tool errors / steps | 11 / 1,810 (0.61%) | 74 / 5,774 (1.28%) |
| Readmissions per launch | 0 / 0, undefined | 0 / 9 (0%) |
| Recorded stalls / worker timeouts | 0 / 0 | 0 / 3 |
| Tokens per verified task | Unknown | Unknown |

Median tool latency fell 18.2% and p95 fell 63.3%. Verified volume fell
31.0% to 4% of the 500-per-day goal. No spend record matched any verified
ID in either window. The 25 review read retries are separate from queue
readmissions. See the [baseline](docs/BASELINE.md) for all denominators,
the 13 failure groups, usage components and exact collection steps.

The shared build remained at a315b0e11a at the cutoff. The first full
candidate ran 39,392 tests in 3,512.9 seconds with 26 failing classes.
Thirteen failed on the isolated base. Corrections to dispatch mirrors,
fixture state and lock ordering passed focused checks. The next candidate
531da43746 includes those repairs and four branches. Its full check began
at 22:48 UTC. T-14090 was held separately. No release credit follows
from a focused test, a private port or a clean replay.

### Measured private changes and rollback

| Change | Evidence and remaining check | Rollback on a separate branch |
|---|---|---|
| Release repairs and path handling | Two guard modules ran 668 tests with two skips and no failures. The 13 original failing classes plus loop checks passed 121 tests with native dependencies. Await the destination suite. | Revert the two path commits in reverse order and hold nested operations. Undo any affected mirror and its source together, then rebuild. |
| T-10163 review advisory | Historical estimate flagged 69 of 289 intent returns and none of 12 clean controls. Changed briefs prevent an exact retrospective. Collect new controls. | Set `SAMPO_FIRST_REVIEW=off` for the pilot. Revert its review and metric commits in reverse order if needed. |
| T-10324, T-10325, T-10328, T-10331 read cards | All four have isolated checks. The new tally checker caught nine false approvals. Three counts met their numerical thresholds in the narrower Sampo sample. T-10325 had 270 of 800. | Revert catalogue changes and pointers first, then each affected card, checker and tests. Retain the original worktrees. |
| T-5612 compact replay | Traced peak allocation fell 96.46% in the 256-call fixture. The output count stayed 8,388,608 bytes. Whole-host savings are unknown. | Revert the backtest and replay changes together, then run test_backtest and test_replay. |
| T-0086 scope attribution | A real Git fixture suppressed 32 unmodified imports while retaining five genuine touches and five notes. Historical eligibility is an estimate. | Revert the hook change and its fixture together. Recheck PostToolUse before re-enabling the earlier behavior. |

Use the receiving commit IDs in reverse order, rerun focused checks and
the complete target suite, then merge through the single release writer.
Any change to the target invalidates the old combined receipt. No task
records or original branches were cleared by this work.

### Next three milestones

1. Land a fully checked candidate and reconcile actual branch evidence.
2. Recover one timed-out task through review and verification with full
   usage attribution. Preserve partial work and stop repeated failures.
3. Observe a full unattended day after the release and restart gates.
   Stop on a false close, a fourth identical attempt or sustained pressure.

The [roadmap](docs/ROADMAP.md) gives owners and acceptance gates.

## December 21 · Results through 22:00 UTC

| Rolling 24-hour delivery metric | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified tasks per day | 29 | 25 |
| Tool step p50 / p95, ms | 44 / 30,345 | 34 / 9,060 |
| Timed tool error rate | 0.69% | 1.36% |
| Automatic retries / launches | 0 / 0, undefined | 0 / 6, 0% |
| Recorded stalls | 0 | 0 |
| Tokens per verified task | Unknown | Unknown |

Median tool latency fell 22.7% and p95 fell 70.1%. Verified volume
fell 13.8% and reached 5% of the 500-per-day target. The six automatic
starts contributed no verified delivery by the cutoff. These are
observations on the running version. The private changes below were
outside that measurement. See the [baseline](docs/BASELINE.md) for
coverage, numerator definitions and costs.

### Evidence from the next private changes

1. T-10737 rejected all 13 examples of invalid release receipts that
   had supported a direct or cached proof. This concerns ordinary
   release mode. Sampo's own strict mode remains enabled. No partial
   run was promoted to full credit.
2. T-9328 reproduced a false close when the reviewed code changed
   within the same second. Review now follows the actual lane trees
   through eligible syncs. The independent merged-diff review still
   works. The lookup adds no Git invocation.
3. T-6159 picked the wrong implementation of a same-named method.
   Qualified names now select the listed range. Repeated ranges parse
   the file once. Builders can use available code without a contradictory
   instruction to read it again. The full Read needed before Edit remains.
4. T-0632 stops the fourth unchanged check after three matching failures.
   A new process sees the same stop. A changed tree can run. The actual
   T-10328 case was a false alarm in the old message. Three different
   trees failed tests, a fourth failed to find a card and a later check
   passed. No live task status was changed to test this.
5. The new worker exit report replayed both windows without changing
   deliveries, errors, stalls, retry counts or launch totals. It matched
   all three zero exits to blocked tasks. The 163 combined tests across
   22 classes, eight additional tests, 95 uncached checks under the suite
   lock and 119 reporting tests passed. The groups overlap. These checks
   cover the changes under review. The full native verdict is separate.

For full rollback omit this series or revert the receiving commits
newest first on a branch. The reporting commit is independent.
For selective rollback, revert the evidence check, the two
working-set fixes in reverse order, the review fix or the whole-pass
eligibility fix as needed. Recheck each affected group and the complete
release. Keep evidence intact. During a review rollback require fresh
independent review of same-second edits. During a receipt rollback
run the suite uncached. See [decisions](DECISIONS.md) for individual
choices. The [roadmap](docs/ROADMAP.md) retains the next three gates.

One additional idle private checkout released 332,820,480 allocated
bytes without a ref change. Use `bash run.sh restore release-715` from
the private cleanup-836-results directory to restore its tracked files.

## December 21 · Integration of lead, card and source checks

**T-14788** now gives the generator and its hooks the same staged inputs.
The retry fixture selected at most five short public catalogue entries.
Two fill attempts used one checker generation. The grading answers were
absent from both prompts. These are offline fixtures with no model calls.

**T-6309** counts distinct read-only lead replies for the cost report.
Five qualifying replies in the fixture account for 140 measured tokens.
The optional suggestion does not itself spawn a scout. On a warm binary
under an 83% single-core cap, 44 of 48 small reads stayed native. The
third lead read in each of four streaks went through Python. Its median
and p95 including startup were 553 and 610 ms, versus 2.16 and 2.32 ms
for the 24 later lead reads. The advisory adds that handoff. Any reduction
in lead spend remains unmeasured. Disable the suggestion with the
`SCOUT_NOTE` switch. Revert the hook and rebuild the binary to remove
its native tracking and handoff.

**T-10739** checks shared string collections and static references.
An isolated comparison on identical source took 20.59 then 14.79 CPU
seconds with the same 893 locations and 4,787 ordered lookups. The
combined check caught five discrepancies in three groups. Resolving
them reduced the baseline to 286 groups at 891 sites. No unresolved
references were reported. The full scan remains opt-in at 14.79 CPU
seconds, above the ten-second target. Revert the integration adjustment
with the lead change before reverting the checker.

The combined branch passed 83 focused tests, 95 tests under the real
suite lock and Python compilation. The six classes under the lock were
selected after discovery. The full release check is separate. None of
the original divergent branches has been granted completion here.

## December 21 at 21:45 UTC · Review corrections and current returns

The latest [branch reconciliation](docs/LANE_REVIEW.md) found 11 current
returns, including three already in the candidate. Seven ownership
mismatches could not be credited to their claiming tasks. No branches
were removed or granted acceptance.

A clean branch diagnostic could previously pass when the merge itself
was unavailable. The regression now withholds ordinary, recorded and
deferred credit. Six altered assertion fixtures that preserved the old
variable names now require independent review. Literal expectation edits
still pass. A changed observation can also send a legitimate refactoring
for review.

In nine sweeps of a 3,000-brief fixture, folder listings fell from 9 to 1
for confirmations and 18 to 1 for mixed work. Median CPU fell from 4.698
to 0.234 ms and 35.854 to 0.376 ms respectively. The lookup reopens each
relevant source and refuses an unstable read. On an unrelated 250-assignment
fixture, the wildcard helper ran once instead of 1,003 times. These results
measure isolated operations. The full native run began on an earlier tree.

Before combining the dispatcher update, 167 tests across 22 classes, two
additional methods, 117 reporting tests and 95 tests under the suite lock
passed. The native dispatcher parity repair passed nine focused checks on
its release parent. Retain the Python lock handling and the matching Rust
pins together. Revert each behavior change on a branch as described in
DECISIONS.md, then repeat the corresponding tests and the full suite.

## December 21 at 21:15 UTC · Delivery, retries and pending integration

| 24 hours ending at 21:15 UTC | December 20 | December 21 |
|---|---:|---:|
| Verified tasks / distinct closes | 22 / 30 | 31 / 45 |
| Verified share | 73.3% | 68.9% |
| Timed tool step p50 / p95, ms | 46 / 33,226 | 35 / 8,531 |
| Timed tool errors / steps | 14 / 1,854 (0.76%) | 74 / 4,918 (1.50%) |
| All observed tool failures / cumulative seconds | 21 / 1,152 | 145 / 1,625 |
| Automatic launches / retries / stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Automatic retry rate | Undefined | Undefined |
| Supervised starts / returns | 0 / 0 | 4 / 4 |
| Verified tasks with linked usage | 0 / 22 | 0 / 31 |
| Tokens per verified task | Unknown | Unknown |
| Unmerged limit refusals | 248 | 288 |

Supervised verified volume rose 40.9% day over day. Tool p50 fell 23.9%
and p95 fell 74.3%. The error rate nearly doubled and verified share fell
4.4 percentage points. The private changes below had no part in those
observations. At 31 verified deliveries the system achieved 6.2% of 500.
A full day at the goal requires 20.83 verified tasks per hour against 1.29
observed. Automatic work has no sample in these windows. There is no
measured model quality improvement or savings per delivery.

### Evidence from isolated repairs

* A replay stop now backs off even with old timeouts recorded as unused.
  A cache hit contributes no duration. A loaded 45-second fixture formerly
  stretched its worker allowance to 135 seconds. A single deadline now
  bounds retries and late results cannot supply proof.
* The interrupted search fixture keeps the same two cheaper attempts and
  one escalation across a deadline. The third incomplete search stops.
  A checkpoint never supplies a verdict. New attempt receipts distinguish
  added evidence from a bare retry and record missing prices.
* An accept timeout used to launch a fix in the reproduction. It now
  launches zero. Historical accept rows without exit status are excluded.
  Until a successful accept is measured, the existing 1,800-second default
  can leave a slow operation running longer.
* The private branch passed 172 replay and landing tests, ten review
  metering checks and 116 script checks. On an isolated copy of Claude's
  346327696f2a tree with the nine changes added, the six previous release
  regressions passed all 95 checks in 63 seconds under the suite lock.
  All 116 script checks also passed there. This was filtered discovery.
  Claude's full run began separately on the five-lane candidate without
  these nine changes. Release and unattended operation remain unproven.

### Rollback and next three milestones

Omit an unapplied batch or revert the receiving commits on a branch.
In reverse order, remove the partial-counter report, the attempt summary
and then the new attempt fields. Revert the accept exception handling
to restore the prior fix route. Revert the legacy replay classifier
before the successful-accept filter. Revert the checkpoint to discard
interruption progress. Revert the worker deadline before the attempted
replay marker. Each commit has a DECISIONS entry. Retain the ledger
and rerun the affected tests and the release gate.

1. Require the full native verdict and independent reviews on the combined
   release. Recheck after any source change. Reconcile the four supervised
   returns against the actual landing before counting delivery.
2. Run a controlled Sampo delivery through plan, return, proof, landing and
   verified close with matching usage. Repeat the close and require zero
   duplicate credit. Reproduce the expensive T-12707 control separately.
3. After release and restart approval, measure a continuous unattended
   day. Stop on an unproved close, a fourth identical failure or sustained
   pressure. Publish the measured rate, full usage coverage and cost.

## December 21 at 20:42 UTC · Measured delivery and private repair status

| 24 hours ending at 20:42 UTC | December 20 | December 21 |
|---|---:|---:|
| Verified tasks / distinct closes | 20 / 28 | 33 / 44 |
| Verified share | 71.4% | 75.0% |
| Timed tool step p50 / p95, ms | 48 / 33,162 | 33 / 8,026 |
| Timed errors / steps | 20 / 1,925 (1.04%) | 59 / 4,653 (1.27%) |
| Broader tool failures / cumulative seconds | 29 / 1,212 | 130 / 1,532 |
| Automatic launches / retries / stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Automatic retry rate | Undefined | Undefined |
| Distinct supervised starts / returns | 0 / 0 | 4 / 4 |
| Verified deliveries with matched usage | 0 / 20 | 0 / 33 |
| Tokens per verified task | Unknown | Unknown |
| Unmerged limit refusals | 248 | 268 |

Both intervals cover supervised recovery. Neither has a measured automatic
launch cohort. Tool timings exclude model latency and cannot establish
end-to-end worker speed. In the latest interval six weak closes, three
pending linked checks, one missing gate and one later refusal account for
the 11 closes without sufficient evidence. Each is excluded from delivery.

Verified volume rose 65% to 6.6% of the 500/day target. At this rate
the gap is 467 per day. The tool median fell 31% and p95 fell 76%,
while timed errors rose 0.23 percentage points. Work mix changed and the
scheduled runner recorded no launches. No autonomous speedup or cost win
can be inferred. The review ledger contains 9.79 million tokens including
8.07 million cache reads, with 63.7% of the total on T-14090. See
docs/BASELINE.md for measurement commands, coverage and the live backlog.

The 39,111-test native release run on tree 4813417c4aa1 ended with six
failing classes in 4,798.6 s. The first repair candidate passed all 95
tests in those classes in 57.6 s with the outer suite lock held. Adding
the subsequent batch exposed one more hook timeout alias regression.
After restoring both aliases, all 19 hook, import and alias tests passed.
A second locked run on the combined changes passed all 95 tests.
These are isolated runs, including real lock acquisition with discovery
filtered to the affected classes. The full native rerun and landing remain
pending. The private branch also protects existing verified deliveries
against duplicate finishes, bounds repeated checkpoint text and makes
deadline causes visible when review messages are clipped.

The next three milestones are to land the independently reviewed train
after the full native run, reconcile the 13 clean returned or reviewed
tips against current checks, and measure cost and completion during a
controlled 24-hour unattended trial after release and restart. Require
zero false completions and zero retries beyond the failure limit. Keep
the runner held until the evidence and resource checks pass.

To roll back, omit an unapplied series. For landed fixes, revert the
receiving commits on a branch in reverse dependency order, then repeat
the affected classes and the release suite. DECISIONS.md records the
individual behavior changes. Do not roll back the task ledger.

## December 21 at 20:03 UTC · Supervised throughput and evidence quality

| 24 hours ending at 20:03 UTC | December 20 | December 21 |
|---|---:|---:|
| Verified deliveries / distinct closes | 20 / 28 | 30 / 37 |
| Timed tool p50 / p95, ms | 47 / 33,162 | 31 / 7,492 |
| Timed tool errors / observations | 20 / 1,916 (1.04%) | 45 / 4,024 (1.12%) |
| Broader tool failures / cumulative seconds | 29 / 1,212 | 95 / 1,410 |
| Automatic launches / retries / stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Automatic retry rate | Undefined | Undefined |
| Verified tasks matched to metered usage | 0 / 20 | 0 / 30 |
| Tokens per verified task | Unknown | Unknown |
| Distinct lane starts / builder returns | 0 / 0 | 4 / 3 |
| Refusals at the unmerged limit | 248 | 224 |

The lead supervised the recovery. No verified delivery in either interval
matched a recorded automatic launch. The zero automated stall count cannot
establish that work was moving. Timings cover tool invocations only. There
were no comparable worker runtime observations. Project spend in the second
interval recorded 1,284,178 tokens across 30 rows, of which 930,348 were
cache reads. The 42,806 tokens per delivery obtained by simple division are
a project-wide ratio. Attributed cost per verified task remains unknown.

Verified volume grew 50% to 6% of the daily target. Median and p95 tool times
fell 34% and 77.4%. Timed error rate rose 0.07 percentage points. Different
workloads and pending installation prevent attributing these changes to
the candidates. The [baseline](docs/BASELINE.md) describes the local replay.

Since 18:35 UTC the window included eight closes and one verified delivery.
Five lacked strong evidence, one awaited linked checks and one was invalidated
by a duplicate finish. Leave those seven out of the measured total. T-14092
in the Sampo ledger records the original strong close at line 970759 and
the duplicate attempt at 970769. The duplicate now returns a usage error
without changing the first delivery's proof. A genuine gate failure still
revokes credit. Thirty checks passed after the failing case was reproduced.

The snapshot contained 3,647 open tasks across 1,612 captured, 1,552 planned,
233 active, 153 blocked, 70 verifying and 27 deferred. The 869 visible inbox
captures overlap those tasks. There were 168 unmerged local task branches.
The separate cached merge view on a315b0e11a had 141 ahead and 85 clean.
Of the clean entries 59 lacked a return, 13 had stale returns, 11 had
returned and two had review. None had current acceptance.

### Candidate checks and rollback

These checks used private branches. Counts overlap. The releases require
independent review and a full check on the receiving tree. Revert the matching
receiving commit on a branch, rerun the named check and then check the whole
result. For a full rollback work backwards through the receiving order.
[Decisions](DECISIONS.md) records the individual changes.

| Area | Receipt and rollback effect |
|---|---|
| Scoped connector rules, pilot proof, cache, report and path decisions | 449 checks in 37 classes. Reverse inventory and fixture corrections with the associated initializers and prefix policy. Reverting the paid-fix change restores an unnecessary builder handoff. |
| Interpreter, input and deletion handling | 136 checks across 19 classes. Reverting restores the earlier input limits or classification on each path. Unresolved cases remain open. |
| T-14793 and T-14787 | 50 evidence checks and 14 nested lane checks. Revert the edit and refusal message together to restore the lock. Revert both entry files together to restore the earlier lane selection. |
| T-14788 | Eight mocked generator and prompt checks. Reverting either separation can expose fixed answers to generation. Keep affected evaluations held if reverted. |
| T-14791, T-4747 and T-13145 | 78 hook and import checks, then 166 combined checks including the full prompt class. Reverting restores the leaked timeout, a one-second timing race or indefinite editing trust. Turn trust off before reverting its expiry. |
| Duplicate finish | Reverting restores a second close evaluation and risks revoking the first delivery. Historical counts remain unchanged. |

The independent Factory lane candidate reduced the median process CPU for
26 reads of 20,000 synthetic events from 4,354.8 to 150.0 ms across three
alternating trials. The initial read rose from 114.7 to 129.0 ms. It also
delivered a synthetic 250-lane report as 200 plus 50 after restart. Before
rolling back the paging change, finish pending pages and retain the optional
cursor table. This lane measurement is separate from delivery throughput.

### Next three milestones

1. Reconcile the release candidate with trunk, run the combined gates and
   test the shared receipt on the actual installed tree.
2. Follow a single owned task through return, independent review, exact
   acceptance, landing and cost-linked delivery. Require one credit after replay.
3. Run a controlled 24-hour Sampo-only unattended trial after supervised
   recovery. Stop on a false completion, repeated unchanged failure beyond
   the limit or sustained resource pressure. The target requires 20.83
   verified deliveries an hour.

## December 21 at 19:02 UTC · Supervised dispatch resumed

| 24 hours ending at 19:02 UTC | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified closes / distinct closes | 20 / 28 | 30 / 31 |
| Timed tool step p50 / p95, ms | 50 / 35,462 | 23 / 4,753 |
| Errors / timed tool steps | 23 / 1,875 (1.23%) | 15 / 3,265 (0.46%) |
| Broader tool failure events / seconds | 32 / 1,254 | 45 / 933 |
| Refusals at the unmerged-work limit | 247 | 205 |
| Automatic launches / retries / stalled tasks | 0 / 0 / 0 | 0 / 0 / 0 |
| Distinct lane starts / builder returns | 0 / 0 | 1 / 1 |
| Verified closes with matched usage | 0 / 20 | 0 / 30 |
| Tokens per verified task / automatic retry rate | Unknown / undefined | Unknown / undefined |

In these adjacent windows, verified closes increased by 50%. Median and p95
tool duration fell by 54% and 86.6%. Workloads differed. The second window
reached 6% of 500. It contained one supervised builder return, no automatic
dispatch and no complete measurement of autonomous throughput. Broader
failures include events outside the timed error definition.

All ten Sampo spend rows in the latter window were after 18:35 UTC. Together
they recorded 446,453 tokens including 300,132 cache reads. None named a
task verified in the window. The old total divided by 30 yields 14,882,
which describes the project window only. The new linked ratio is unknown.
No retry rate exists with zero automatic launches.

The snapshot had 3,721 open briefs. It included 1,661 captured, 1,593 planned,
233 active, 138 blocked, 70 verifying and 26 deferred. The 914 visible inbox
captures overlap the task list. The cached merge view on a315b0e11a listed
141 ahead, 84 clean and zero clean with current acceptance. Of those 84,
61 had no return, 13 had stale returns, nine had returned and one was reviewed.
At 20:25 UTC a separate Git check found 168 branches with
`git for-each-ref --no-merged=a315b0e11a --format='%(refname)' 'refs/heads/foreman/T-*'`.
The historical 19:02 count is unverified as those refs can move.
A clean checkout does not establish proof or review.

At 18:55 UTC the trunk check completed its listed commands. The test runner
reported a partial pass, 38,867 local tests plus 132 joined from 34 classes,
230 skips and three expected failures in 2,140.8 seconds. Keep that label.
The full 38,999-test receipt belongs to the earlier candidate. The partial
trunk result adds up to the same total with a different source and job count.
See the test receipt extracts below and the 19:02 source table in
[the baseline](docs/BASELINE.md).
No credit for a completed full unattended day or a fresh T-12707 reversal.

### Seven changes in the eight-commit follow-up

The eighth commit recorded results. The earlier eleven commits covered
T-14773, T-14772, T-5703, T-7964, T-9056, T-2257, T-5859, T-3034 with T-3715,
T-14775 and two reporting changes. Six corrections sit between the batches.

Revert each receiving commit by its title on a branch, run the listed checks,
then rerun the release check on the resulting tree. For a full rollback undo
in reverse order. Revert the identity change before the scan consolidation.

| Change | Evidence and rollback effect |
|---|---|
| T-14777 refusal categories | In a constructed 113-event fixture, 63 missing tool labels became 60 known categories and three unknown. Production distribution is unknown. Reverting restores the old grouping. |
| T-10629 filing scans | Eleven archived categories went from 22 filing lookups to two. Reverting restores the repeated reads. |
| T-10629 filing identity | Edited reports retain their owner across weekly rollover. A quote in another task cannot take that identity. Reverting restores text-only matching. |
| T-14778 judge checks | A direct SessionStart invocation now leaves a usage event only after a recorded answer. The canary was wired already. Reverting removes this accounting. |
| Factory browser jobs | The 16-CPU scheduling test capped Factory browser jobs at three per wave. Three Chromium checks ran in the 52-test group. Reverting restores unrestricted scheduling within the pool. |
| Task-linked usage | All 61 flow tests passed with read-only recovery history. Reverting removes coverage and lane activity fields. |
| T-14706 proof handoff | The reproduced missing-proof refusal triggered one extra fix round before and zero after. Acceptance still waits for proof. Reverting restores the retry. |

These changes are private candidates. The next milestones are a checked
release with bounded browser work, one metered verified delivery through
the normal train, then an unattended day. See [the roadmap](docs/ROADMAP.md).

## December 21 at 18:50 UTC · End-to-end checks on the follow-up candidate

T-2257 removed 61 more Git invocations from the landing. For the 21 ordinary
refs, Git checked the ref directory and the whole ordered set in two calls
instead of three per branch. A moved or ambiguous ref falls back to fresh
individual checks. The 21-task fixture finished in 183.319 seconds. Against
the original 172.437 seconds this was 10.882 seconds slower. All four call
reductions together saved 124 of 1,409 landing calls. Setup stayed at 785.
[The three runs](docs/BASELINE.md) give no evidence of a wall-time speedup.
Revert T-2257 separately to return to individual branch reads.

T-14772 now tests a changed Rust source hunk against a named integration
test in the same package. The green control and reversal must agree on the
test. A compiler error cannot stand in for the test failing. The isolated
Cargo run passed 145 tests. Discovery covers conventional tests/*.rs files
with local dependencies available offline. Custom harnesses need separate
evidence. Revert T-14772 to remove this mapping.

T-14775 reproduced a launch that could never recover its brief and a second
task displacing the worktree's owner. Both failed before the fix. The
revised builder and role group passed 162 tests, including a focus change
between checks. Revert T-14775 to restore the old launch instructions and
ownership behavior. Test a real isolated launch on the installed version
before crediting any saved builder turns.

The integration owner reported one supervised builder after the 18:35 UTC
resume. The earlier windows had no launches. Reconcile this attempt with a
reviewed landing and verification before counting a delivery. The 500 per
day goal and the token cost of autonomous work remain unmeasured.

## December 21 at 18:37 UTC · Measured follow-up work

These are private candidates. No worker, queue or inbox credit is assigned.

| Controlled observation | Original | Revised |
|---|---:|---:|
| Git starts during setup of a 21-lane fixture | 785 | 785 |
| Git starts during its landing | 1,409 | 1,346 |
| Closed fixture tasks | 21 | 21 |
| Wall time for setup and landing, seconds | 172.437 | 160.492 |
| Network canvas draws across four still state events | 12 | 4 |
| Synthetic 950-line checks fully read on the first invocation | 3 of 4 | 4 of 4 |

The Git counters came from the same isolated test in both runs, using
`test_train.PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_as_one_train`.
Each saved 21 starts. T-5703 combines tracked paths and line counts. T-7964
avoids ancestry work without a merge stamp or reviewed tip when a negative
answer suffices. T-9056 defers scope reads until a conflict needs them. No
other measured Git caller count changed. That gives 4.47% fewer starts during
landing. One run per version under changing load cannot establish the wall-time
gain. Revert the three receiving commits independently to restore those reads.

T-3034 and T-3715 paint after refreshing the graph and its highlights. The
test measured synchronous canvas draws in Chromium. Revert that dashboard
commit to restore the intermediate frames. T-14773 keeps the fast read and
bounded second inspection. The costliest 61,251-byte fixture timed out at 2.217
CPU seconds before the change. With the new default it finished in 2.6303
seconds, then took 0.0017 seconds on repeat. The goal here is a complete
decision on the first invocation. A stricter explicit limit still refused the
changed file. Revert T-14773 to restore the original default. No managed
project or live acceptance script was used.

## December 21 at 18:22 UTC · 230 changes on trunk

Check 1221-1726 ran 38,999 tests in 2,708.6 seconds with 39 skips, three expected
failures and no failing classes. Commit 15cb3cafe8 has the exact tested tree
7d9cc5ebafb6393c66a83a26978b828809d0eb4d. Only CHANGELOG.md changed in
a315b0e11a. Its separate trunk check started at 18:17 UTC. No release credit for
the follow-up candidate. The next 54 changes replayed against the new changelog,
producing tree 2bcb44c0127b. Keep T-5859 in the later candidate. Its final rule
keeps shared receivers in the original order. It passed 125 focused tests.

### December 21 test receipt extracts

These transcriptions of the local test summaries remain unverified from this
checkout alone. SHA-256 prefixes identify the files read on December 21.

| Candidate | Local receipt and lines | SHA-256 prefix | Tests run here | Jobs | Seconds | Failing classes |
|---|---|---|---:|---:|---:|---:|
| 219 patches | 1221-1443/log 6336–6338 | e634c17e32ce2212 | 38,995 | 7,252 | 4,010.8 | 13 |
| 228 patches | 1221-1642/log 5950–5952 | 1ae8e9c488e7f188 | 38,999 | 7,470 | 2,536.8 | 3 |
| 230 patches | 1221-1726/log 5884–5886 | 4ca662b90c173c4f | 38,999 | 7,199 | 2,708.6 | 0 |
| a315b0e11a | trunk-check-1221c.log 5 | 5f647f8c4dea9cc0 | 38,867 | 8,340 | 2,140.8 | Partial |

The last row joins 132 tests across 34 classes and records 230 skips. Exclude
it from the comparison. Subtracting 2,536.8 from 2,708.6 gives 171.8 seconds
longer. Subtracting 2,708.6 from 4,010.8 gives 1,302.2 seconds less. Host
load and job counts changed. A speedup on comparable workloads remains
unmeasured.

For a rollback, reproduce the failing case on a private branch. Identify the
specific receiving commit with `git log 37d0d0821c..15cb3cafe8 -- path`. Revert
it and dependent changes newest first, then run their regression tests and the
release checks. Preserve history. The final changelog commit is independent.
The earlier time-stamped sections below record what was known at each cutoff.

## December 21 at 17:58 UTC · Supervised throughput

| Sampo, 24 hours ending at 17:58 UTC | December 20 | December 21 |
|---|---:|---:|
| Verified closes / distinct closes | 16 / 23 | 33 / 34 |
| Timed tool p50 / p95, ms | 53 / 30,345 | 20 / 4,747 |
| Errors / timed steps | 24 / 1,866 (1.29%) | 10 / 3,010 (0.33%) |
| Broader tool failures / seconds | 35 / 1,258 | 28 / 775 |
| Worker launches / retries / stalled tasks | 0 / 0 / 0 | 0 / 0 / 0 |
| Retry rate / tokens per verified task | Unknown / unknown | Unknown / unknown |

Verified delivery rose by 17 per day. Median and p95 tool time fell 62% and
84% across different workloads. Seven refused finishes accounted for 744 of 775
failure seconds, roughly 96%. There were no recorded launches to measure autonomous
throughput. The supervised day reached 6.6% of 500. No model-quality or cost gain is
established. See [the baseline](docs/BASELINE.md) for window selection and coverage.

**Backlog.** There are 3,709 open briefs. The 900 visible inbox captures may already
be represented in that set. Do not add the totals. Of the 195 conflicting Sampo tips
in the earlier comparison, 82 conflict in CHANGELOG.md, 68 in cli.py and 53 in lanes.py.
Counts overlap. Just 28 have three or fewer conflict paths and no documentation or
changelog conflicts. That is an upper bound on a file-count filter alone. A model
proposal during a train cannot resolve the backlog of earlier review holds.

**Candidate changes.** T-3503 inherited the existing zero core limits, saving 13.2%
CPU on a paired Python exam sample and 3.3% across four broader checks. T-5859 remains
off by default. With synthetic replies, the first combined peer resolver and process
counters passed 765 tests, including the full train module. The same change with the
new trunk changelog passed 88 focused checks. Subsequent review found that two
blocks could still be reordered despite a dependency. A stricter variant passed
133 checks. On that variant eleven synthetic trials took 24.27 ms to park,
106.58 ms for a first merge and 103.08 ms to rebuild at the median. Every accepted
rebuild repeated verification. These figures omit real inference and linked suite cost.

The 124 per-class records in that run reconcile with 51,726 Git starts. Four classes
account for 25,197 (48.7%). PipelineLanesTrainFirst alone started Git 10,431 times.
These counts include setting up the lanes. They cannot be treated as production costs.
Revert T-5107/T-6050 to remove the optional counts. Older readers ignore them.

T-10415 keeps a comment edit from reviving a failed review. The refusal
fixture previously started a pilot each time. Now a stable refusal prevents a
process start, the second identical refusal skips the gate read, and a changed
tip or brief allows a fresh check. A change in a referenced helper still invalidates
the comparison. The older work areas remain intact.

**Rollback.** Revert receiving commits in reverse order. The admission change
leaves its extra brief fields inert, and the comparison change restores whole-file
stamps. Unset SAMPO_HUNK_RESOLVER to disable conflict proposals, then revert T-5859
to remove them. Reverting T-3503 restores the unconditional child callback.

**Next releases.** First complete both independent release checks. Then demonstrate
one approved worker return through review, integration and proof, with usage recorded.
Finally measure an uninterrupted day with comparable costs, unique verified closes
and a check for lost or falsely completed work. See [the milestones](docs/ROADMAP.md).

## December 21 at 17:35 UTC · Corrected integration candidate

The 219-patch check (1221-1443) ran 38,995 tests in 4,010.8 s with 13 failing classes.
The 228-patch check (1221-1642) ran 38,999 in 2,536.8 s with three failing classes,
39 skips and three expected failures. All 13 earlier failures cleared. Wall time fell
1,474 s (37%) across different trees and host loads. This comparison cannot isolate a
code speedup. The three new failures reproduced locally. Correcting the machine page's
CLI name and recounting the roles note in MASTER.md cleared all 29 tests across the three
classes. The full 230-patch check (1221-1726, tree 7d9cc5ebafb6) is in progress.
The next 47 patches remain separate. No live launch, close or merge is credited here.

The follow-up diagnostics matched 67 of 123 simple single-file pytest requests across
35 briefs. Deduplication saved 134 of 388 method references (35%). All requested names
matched for 25 briefs, some for two and none for eight. In an earlier limited native
trial, 72 of 73 selectors ran 232 tests with three skips and no failures. Neither name
coverage nor this partial run proves acceptance. T-11995 separately passed 140 tests
and T-12380 passed four named methods on candidate 1775e7133bd0. Both need current
trunk review. No branch conflict or acceptance requirement was waived.

To roll back these changes, revert the corresponding receiving commits in reverse
order. T-12380 removes keyword diagnostics, T-4780 restores the former watchdog sleep,
T-14770 restores unknown at the cap and T-14584 restores the combined failure streak.
Reverting either the table recount or CLI name reopens the matching failed checks.
The supervised measurements below remain the last sampled 24-hour windows.

## December 21 at 17:05 UTC · Recovery and merge readiness

| Sampo, 24 hours ending at 17:05 UTC | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified closes / distinct closes | 16 / 23 | 33 / 34 |
| Timed tool step p50 / p95, ms | 45 / 15,556 | 19 / 4,799 |
| Errors / timed tool steps | 30 / 2,804 (1.07%) | 11 / 3,069 (0.36%) |
| Broader failure records / total seconds | 46 / 1,428 | 29 / 776 |
| Recorded launches / retries / stalled tasks | 0 / 0 / 0 | 0 / 0 / 0 |
| Retry rate / tokens per verified task | Unknown / unknown | Unknown / unknown |

Supervised delivery rose by 17 verified closes. The latest window reached 6.6% of the
500 per day target. Neither window recorded worker launches. Tool step median fell 58% and
p95 fell 69% across different workloads. The newer window still spent 744 of 776 failure
seconds on seven refused finishes. No per-patch speedup, autonomous capacity, model latency
or token savings can be inferred from these windows. See docs/BASELINE.md for reproduction.

**The merge queue.** At 16:40 UTC, the same 198 distinct Sampo tips were compared against
trunk 37d0d0821c and the 228-patch candidate at tree 7f52c2129760. Each had 195 Git conflicts,
two mechanically clean results and one unchanged tree. Of 168 unmerged conventional task
branches, 167 conflicted. Across 84 clean work areas, 82 entries still conflicted. A clean
working directory answers a different question from merging into current trunk. No review
or task status was changed by this comparison. Receipts are in tipdelta-681-results.

**Measured fixes in the follow-up candidate.** Reusing an identical adjacent named acceptance
command and reducing repeated syntax walks lowered one three-criterion run from 34.106 s
to 19.071 s (44%). All 70,224 cache units across 1,835 sources matched. A train fixture
leaving a partial output on every run spent four attempts before the change and two after.
The runner now budgets untimed methods in partially timed classes. CPU reporting survives a
receipt write failure. Receipt publication syncs the data before old records are retired.

A synthetic request exposed local information on three context routes. All three now withhold
gate and CI command text. A broken privacy list prevents the model call. An affected check
now recognizes explicit same-file Python and shell self-tests, named Rust unit results and
direct tests linked through a tracked HTML generation notice. A Cargo run with zero matching
tests produced a green verdict in development and now refuses evidence. A detached timeout
produces a separate ledger event. No managed repository or live review was used as a fixture.

**Release state.** After the 16:17 UTC reboot the native run on 7f52c2129760 reproduced
one site wording failure by progress 639. All eight checks in that class passed on a
separate one-line correction. Both that tree and the follow-up require their own complete
native checks before landing. The reboot cause remains unknown. Reclaimed 6,002,102,272 bytes
from 18 idle private clones without discarding their Git history. Restoration was rehearsed.

**Rollback.** Revert the receiving commits in reverse order. T-9933 removes timeout
telemetry, T-4268 separates CPU reporting and durable receipt publication into two commits,
T-14276 restores previous estimates and T-12137 restores post-run identity capture. The three
T-14744 commits independently remove generated links, Cargo and script proof. Hold outbound
reviews before reverting T-14768. T-3603 and T-6369 restore previous cache preparation and
acceptance execution. Revert T-2852 to restore the previous site wording. Fixture corrections
only affect tests. No state migration is required.

**Next three milestones.** First complete exact-tree verification and replay the accepted
stack. Then reconcile outstanding Sampo reviews in small batches using fresh tip identities
and passing checks. Finally run a bounded Sampo-only unattended trial with worker launch,
model usage, retry and independent verification receipts before adjusting concurrency.

## December 21 at 15:41 UTC · Release repairs and test scheduling

The 219-commit candidate at tree `31a0908fb69a` had five nonzero classes through progress 988. The strict privacy refusal, roles documentation, prompt inventory, index size and features page repairs address these. The same missing verb also broke the showcase. On the fresh 28-commit follow-up replay at `cc6054463143`, all 87 cross-checks passed including the five affected classes, the showcase command list and the early documentation check. A sixth failure at 1,384 was another missing roles check. All 51 doctor checks passed on the replay. The wider private run of the five repairs had one skip with the network disabled. A separate offline Chromium check confirmed the roles entry, count, filtering and width at 400 and 1,280 pixels in both themes. The external diagram library remains unverified. The integration owner still needs a full check of the exact receiving tree.

The earlier live trunk check at 14:42 UTC and the sentinel ending at 15:41 UTC reported the same code tree under different environments. The latter reported two failures. This does not establish equivalent results or justify reusing a pass across environments.

Two further changes let a detached check yield to foreground work and share the suite lock with runners that use a separate cache. The [controlled comparison](docs/BASELINE.md) shortened foreground time 41.7% and removed overlap. Time for both jobs grew 10.4%. The goal is an earlier reliable gate result on the critical path. The second suite can wait longer, especially if it starts after a large release. A suite can still proceed after half its deadline. Keep the current time bounds and inline priority. Let older runners finish before switching versions because they use the old lock location.

The same two 24-hour windows ending at 15:00 UTC show 16 to 33 verified supervised closes. Timed tool p50/p95 fell from 46/12,352 to 21/6,406 ms and errors from 1.11% to 0.32%. There were no recorded stalls or launches in either window. Retry rates, model step times and tokens per delivery remain unknown. These windows precede the scheduling fixes. No unattended rate has been established.

To roll back scheduling, revert the receiving T-3541 lock commit and then the T-1463 detached-priority commit. The release repairs can be reverted individually in reverse order as described in [DECISIONS.md](DECISIONS.md), restoring the corresponding failures. The next milestones are an exact-tree release with all failed classes resolved, review and acceptance of the remaining lane tips, and a controlled 24-hour run after authorization to resume.

## December 21 at 15:05 UTC · Correctness of planning and review

A planner fill removed a repeated criterion and silently redirected step evidence from a required file to a directory check. A second case accepted a new step after the model repeated one of its criteria. Both failed before the change. Preserving stored positions and checking references before writing fixed both cases. The 193 planning tests passed in 63.6 seconds.

One real failure and 15 invalid historical fixtures produced 12 confirmations before the ledger correction and one afterward. A command naming no tests also received confirmation. The corrected finding, review, usage and capture checks passed 37 tests in 27.0 seconds. The fixtures measure classification errors, not their production frequency.

The 540 train tests passed in 410.7 seconds on the preceding group's last code change, including the parallel-lane case. Its outer launcher ended early. The independent runner reported OK, 540 executed, zero failures, no partial result, no cached or joined work. The final 213 checks on that group passed in 242.2 seconds. T-11328's four modules passed 384 tests in 408.2 seconds. T-13507's literal selector `test_drive` matched nothing. The ten existing drive modules passed 167 tests in 70.8 seconds. Its launch and dependency conditions are in `test_drive_side`. Selections overlap. No new live completion is counted here.

See [the acceptance scan](docs/BASELINE.md) and [rollback decisions](DECISIONS.md). The previous two 24-hour windows compare supervised work. Autonomous throughput, token cost and model quality still require observations after authorized resumption. Release on an independently verified receiving tree, check one supervised task through close, then measure an unattended day.

## December 21 at 14:45 UTC · Trunk result and a parallel close race

All seven commands in the trunk check at `37d0d0821c` returned zero. The plugin suite reported **partial tests** with 38,613 tests in 1,927.4 seconds, 159 skips and three expected failures. The command ran 127.4 seconds over the 30-minute target. It used a different environment and worker count from the native release run. An independent full check of the 219 started at 14:43:04 UTC on `31a0908fb69a`.

A separate private train run on the first four changes after the review group reached 537 tests with one failure. The [controlled reproduction](DECISIONS.md) exposed an unprotected initial snapshot. The corrected full train selection was in progress at this snapshot. Require its own verdict.

Of the 41 named batch matches, two were reverted and two have outstanding review requests. Compare 26 with their inner merge, seven with the outer batch and three with later changes. Only T-10631 had the original delta and retained all final file contents. Its 101 criterion rows repeat ten distinct checks. All ten content checks passed. Eleven slate items have task records and file references. This evidence cannot supply a missing return or audit. Private comparison files are in `nested-map-645`.

## December 21 at 14:39 UTC · Browser verification and merge recovery

The 324 Factory view measurements took 58.2 seconds, down from 190.4 in the [isolated comparison](docs/BASELINE.md). The checks now reject an error screen and clean up the server even if browser startup or shutdown fails. The two T-12236 functional selections passed 93 and 100 tests. Another 29 UI tests passed. The December 17 review hold still requires independent resolution. T-14680 and T-14681 are done. T-12452 remains captured under the planned batch T-13545, which has a request for changes.

The train now separates probes from candidate attempts and remembers repeated clean candidates. A fresh checkout rereads the counts. The 39 historical batch matches explain missing returns without supplying approval. A separate fix requires an actual answer from each planted comparison. [Decisions and rollback](DECISIONS.md) cover the limit of eight remembered trees, cleanups and the slower HookDelay observation.

All changes here are awaiting integration. Verification and browser timings do not establish a change in autonomous throughput, costs or model quality. Keep the most recent adjacent-day measurements below until a new Sampo-only window is available.

## December 21 at 14:18 UTC · 101 changes landed and the next candidate replayed

The release passed its own full check in 42 minutes 12.5 seconds. All 101 applied changes matched the expected intermediate trees and subjects through `fd98dc0f48`. The changelog then advanced trunk to `37d0d0821c`. The T-14733 trunk check was still running at this snapshot. The next 219 changes replayed independently to the same tree `31a0908fb69a`. They still need a full verdict and landing. No task receives credit for replay alone.

In the [adjacent supervised days](docs/BASELINE.md), verified closes rose from 16 to 28 (+75%). Tool step p50/p95 fell from 46/10,658 to 21/6,546 ms and tool errors fell from 1.12% to 0.27%. Both windows had zero recorded launches, retries and stalls. Retry rate and tokens per verified close remain unknown. The windows ended before this release landed. They cannot establish an autonomous gain or savings.

The [follow-up decisions and rollback steps](DECISIONS.md) cover malformed usage, duplicate transcripts, verification deadlines, paused calls, audit inputs and the gate wait message. In controlled checks the stale transcript counted 1,002 context tokens instead of 12. The corrected readers both returned 12. A nested test with 3,000 seconds of history and two cold classes received a 4,512-second deadline instead of 600. Those are fixture results.

Next, verify trunk and the 219 on their respective trees, verify the review fixes independently, then reconcile outstanding proof and close work. Builders remain paused. A day of unattended delivery and the 500-per-day target remain unverified.

## December 21 at 14:00 UTC · The missing definition in a full context pack

All 13 T-6815 selections succeeded. The real Sampo source still exposed a problem. Asking for the rank function in callcards put the right module first, but its first 30 signatures omitted the function. The new pack leads with a named definition and retains the same 1,500-token estimate. The cold command took 21.59 seconds, down from 45.26 in one pair of isolated checkouts. The warm command took 4.30 seconds, up from 4.14. [The replay](docs/BASELINE.md) measures context preparation only. Model quality, task completion and spending were outside the trial.

The six-class merge selection and 73 focused tests passed after separating the new batch test from the large shared fixture. A separate [decision record](DECISIONS.md) explains the failure and rollback. These are candidates pending independent integration and full verification. The builder hold remains in effect.

## December 21 at 13:37 UTC · Release held after a screenshot failure

The second native attempt on tree `22dbeeb96790` ran 38,613 tests in 2,686.4 seconds and exited 1. OutputHook passed. HandCloseSurface missed a freshly written frame. A second isolated control admitted an unrelated future-dated frame. The repair uses the two images the shot tool validated for the requested page. All 168 checks in the focused group passed. A third full run started at 13:20:42 UTC. Require its own successful exit and independent review before landing.

The seven T-14308 modules passed 2,801 tests, including real browser checks. After the ledger correction 908 checks passed on the same private tree. A separate selection of 576 tests found a local deadline failure and reported one skip. The failure also reproduced without the new audit changes. After correction the runner reported success across 1,226 tests, including the audit and card modules, with one skip. The private temporary directory used normal shared-directory permissions inside its isolated parent so the shared-parent refusal check could execute. These are overlapping selections on different revisions.

The [13:00 comparison](docs/BASELINE.md) still gives 16 and 28 supervised verified closes per day. The [candidate inventory](docs/LANE_REVIEW.md) found 73 open primary IDs in the 13:23 snapshot. The scheduler is held. There is no new unattended result, estimated completion date, or measured saving in model spending. For the next milestones see [the roadmap](docs/ROADMAP.md) and for reversals see [the decisions](DECISIONS.md).

## December 21 at 13:00 UTC · Supervised progress and outstanding release checks

[Two adjacent days](docs/BASELINE.md) show 16 to 28 verified closes, tool p50/p95 of 46/10,360 to 22/7,027 ms and 1.15% to 0.27% tool errors. Both had zero starts, retries and recorded stalls. Tokens per verified close and retry rates remain unknown. The seven-day all-in estimate rose from $11.32 to $11.70 per landing after correcting the price of one-hour writes. Spending did not change in the replay.

The full candidate check on `22dbeeb96790` ran 38,613 tests in 2,625.8 seconds. One class failed because the output fixture had accumulated enough prior runs to select a different summary. The earlier 4,750.9-second check had 22 failing classes. Priority, placement, code and workload differed. Neither result credits a delivery. At this snapshot the clean-store rerun was pending, the builder pause remained in effect and 500 autonomous deliveries per day remained unproved.

Private checks passed 166 output and repository tests, 513 timing and step checks, 590 billing and reporting tests, 185 scheduling tests and 184 pilot and caller checks. These selections overlap and span different commits. A follow-up passed 23 billing checks including malformed input. See [measurement limits](docs/DIAGNOSIS.md) and [decisions and rollback](DECISIONS.md).

The [next milestones](docs/ROADMAP.md) are an exact release and a reliable full check under 30 minutes, one end-to-end verified Sampo delivery with a sub-five-minute close, then an unattended day with measured cost, quality and throughput. Keep the normal review and proof requirements for each.

## December 21 at 12:17 UTC · Pending integration and check coverage

The 101-commit release and the 172 later commits are separate candidates. Two independent replays of the latter agreed on all 27 groups before adding a release note. A wider module check then found one stale expectation for hook-free cards. The correction requires both added fields, including on cached calls. See [decisions and rollback](DECISIONS.md). Review, a full check on the receiving tree and task-level proof still govern delivery.

The 10:55:14 UTC check on `e90dd8eafe` ended incomplete. Its Sampo receipt `01797850514533067351-2406514-w4a056f51.json` records 15,238 tests in 1,787.1 seconds. Some job was waiting for a slot for 1,659.1 seconds. That is concurrent waiting, so it cannot all be subtracted from elapsed time. The report labeled 6,079 stopped jobs as classes. In fact 4,399 of 5,821 classes had unfinished work. The last-run display now separates both units.

Of three failed classes, the census subprocess timed out and the repeated-class review reached its deadline. The replay mismatch was reproducible with no native toolchain. The original runner environment remains unconfirmed. With a private offline Cargo build, 17 tests covering the affected methods passed in 95.7 seconds with no skips. The rerun establishes behavior on the private source only. The observation window and all-in cost comparison below are unchanged.

## December 21 at 12:00 UTC · Supervised results and cost accuracy

Verified closes rose from 16 to 28 over two adjacent days. Tool p50 and p95 fell from 46 and 10,086 ms to 22 and 7,224 ms. Failures fell from 30/2,569 to 8/2,943. Both days had zero launches, readmissions and recorded stalls. Retry rates and tokens per verified task remain unknown. Long verification steps consumed 8,109 summed seconds on the second day. The [baseline](docs/BASELINE.md) gives coverage and limits. The observed pace would need a further 17.9-fold increase to reach 500 verified deliveries per day, even before establishing autonomy.

The private all-in repair prices each model's tokens separately and includes 49 previously omitted landings. On the same usage records the estimated dollars per landed lane change from $16.27 to $11.32. The change in estimate reflects accounting. Looking up the denominator used 93% less process CPU in one comparison. No model settings, paid routes or live task records changed. See the [decision log](DECISIONS.md) for rollback.

## December 21 at 11:46 UTC · Native check and placement controls

The 97-commit native candidate failed 22 classes across 38,607 tests in 4,750.9 s, with 42 skips and three expected failures. It spent 18,190.1 CPU seconds. On identical code the 289 tests from those classes fell to one failing class with a separate temporary root and passed after renaming the fixture home. Those checks took 69.4 and 63.9 seconds. The checkout stayed in place. The test log directories are `1221-1021`, `1221-1142-tmpA` and `1221-1144-tmpB`.

The original path check misclassified real deliverables in projects below a directory called night. Two controls reproduced this. All 58 targeted proof tests passed after the correction. The detached start and synthetic username fixture checks passed 28 and six tests respectively. These are private, overlapping diagnostics. No release pass or live task credit follows. See [the release fixture decisions](DECISIONS.md) for rollback.

## December 21 at 11:23 UTC · Integration and verification

All 170 follow-up commits replayed on the private release candidate `bb2e596448`. Author, timestamp, message and cumulative tree checks passed. The importer hit its text budget at commit 159. Splitting at commit 105 preserved the budget and passed both preflights in 26.2 and 19.2 seconds. The receiver recognized both ends of every group and rejected eight altered checkpoints. See `linear-579-results/README.md`. This rehearsal predates the new lane hint and any receiving release note. Review and a full run on the actual receiving tree remain outstanding.

The [branch comparison](docs/LANE_REVIEW.md) found 42 task checkpoints that hide earlier work. The hint preserves all existing review outcomes. All 339 named methods for ten urgent briefs have a passing run on one private revision. Two constrained startup failures remain visible in the [timing comparison](docs/BASELINE.md). These results provide zero live task credits. See [the decision log](DECISIONS.md) for rollback.

## December 21 at 11:05 UTC · Python caller search

Fixed two false passes on omitted sites and a failure on multiline imports. In a [controlled checker replay](docs/BASELINE.md), one token scan per file replaced two. Median checker CPU fell from 15.964 to 5.026 ms across twelve files. The complete caller search and automatically handling long output still need separate evaluation. Keep T-11374 open.

A separate pass over ten urgent Sampo briefs identified 339 unique diagnostic methods. The private `b6befd773b` passed 295 of those methods across two runs, covering all named methods for nine briefs. The other 44 were scheduled on the previous tree. Every task retains its own review, proof and acceptance requirements. See [rollback decisions](DECISIONS.md).

## December 21 at 10:47 UTC · Context quality

A controlled replay increased complete and accurate Python outlines from 30 to 44 of 50 inputs. All six remaining large files used the ordinary fallback. The same 30 successful responses required 80.2% fewer internal JSON bytes. Neither token savings nor code quality in a live builder follows from this result. See the [replay and two usage windows](docs/BASELINE.md).

The library hook also reproduced a second note for an active task after 50 other claims. When its current task list is available, the hook now evicts an inactive record first. A replay separately distinguished the intended imported library from an unrelated language note. The [child-specific checks](docs/INBOX_REVIEW.md) identify what remains open. No production settings changed.

## December 21 at 10:39 UTC · Verifying the release and selecting the next work

The 91-commit VM run did not clear the release gate. It ran 38,603 tests in 6,537.4 seconds with eight failing classes, 43 skips and three expected failures. The 97-commit correction passed 332 focused tests with no skips, including all eight classes, in a 12 GiB guest. The independent full run remains in progress. No release credit follows from a focused pass.

After moving two documentation entries, 149 subsequent patches reproduced their expected changes on the corrected tree across 20 groups. All 34 sweep tests passed with the additional restart and child cleanup changes. The interruption tests cover an assigned process handle and ordinary unwinding. A hard kill or failure before the launch returns a handle is outside that evidence.

The [selection comparison](docs/BASELINE.md) separates seven children with only parent checks from the three other no-wait queue candidates. The smaller selection shrank from 130 to 28 methods. Every one of the 698 methods across the broader sample is still needed. This pass credited zero tasks. For rollback of code and tests use the matching entries in [the decision log](DECISIONS.md).

In the two supervised 24-hour windows ending at 09:00 UTC on consecutive days, verified closes rose from 13 to 29, median steps fell from 46 to 30 ms, p95 rose from 7,441 to 11,102 ms and tool errors fell from 0.99% to 0.54%. Each window had zero autonomous launches, retries and stalls. Retry rate is undefined. Token usage per verified task is unknown. No autonomous rate or causal gain can be inferred from these windows.

## December 21 at 10:16 UTC · Uncached release attempt

The isolated run on `24e91f48602c` finished 38,603 tests in 6,537.4 seconds using 15,992 CPU seconds. All 5,836 classes ran. Eight failed, with 43 skips and three expected failures across the run. This blocks the release. See private `vm-496-results/logs/full` and [the corrective decisions](DECISIONS.md). The earlier native and restricted runs had different failure sets. No single combined green follows from those runs.

The 8 GiB guest reproduced the five environment-related failures together. Both council classes passed unchanged at 12 GiB. The same 8 GiB guest then passed 143 tests covering disk placement, deterministic local name resolution and repeated plan adoption. A separate check reproduced the timing window between publishing a queue note and saving the hold. Thirteen focused turn checks and six stream checks passed with the corrections. Require a fresh complete run on the exact receiving tree.

## December 21 at 10:05 UTC · Diagnosing partial checks

The [same 698-test selection](docs/BASELINE.md) completed with zero failures, skips or omitted jobs on the private diagnostic tree after supplying the browser and enough room for its threads. The new job index narrowed investigation to seven tests across four classes. A successful targeted run missed a browser startup failure in a larger run. Keep one complete check on the exact release source before landing. The 103 briefs still require individual acceptance decisions.

The synthetic integration test also reproduced an old revert blocking a newer verified merge when the two receipt timestamps were out of order. Five tests passed with matching and deliberately missing delivery evidence. The new rule only covers strict direct replacements. An incomplete history, unsupported older record or plain reapplication stays blocked. No incident outside the Sampo fixture was attributed to clock order.

Dry finish now warns on a missing required linked test where read-only selection can establish that gap. An inline test by itself still cannot supply hunk proof. Both previews and aggregate checks remain separate from task completion.

## December 21 at 09:56 UTC · Private release follow-ups

* Claude received the two [review groups](DECISIONS.md) for independent review. The first passed 622 tests, the second 167, each including the 13 repository checks with zero skips. Fixes include a path to paid automatic recovery after a local refusal, missing prices reported as zero, and unconfirmed checks that could be blamed on an edit. Five model steps with a simulated unavailable route now stop after eight attempts instead of ten. A real-world dollar or model-quality gain remains unmeasured.
* The corrected T-12532 and T-13206 tree passed 336 tests in 364.4 s with no skips. The requested `test_lanepilot -k sweep_pass` and `test_serve -k sweep_stale` filters passed five and three tests respectively. A stale scheduler tick waits for the lock owner to exit. This differs from the literal request to end an arbitrary stale owner from the tick. Test the replacement under an authorized long-running session before claiming unattended recovery.
* The [costed batch](docs/BASELINE.md) fit 103 open briefs into 698 tests. Four skips made the run partial. The class estimate understated all-in CPU by 9.451 s. This leaves task closes and live throughput unchanged.
* The next three milestones are an uncached whole-tree release check with matching task proofs, an isolated merge and recovery trial covering historical and repeated failures, then a 24-hour supervised ramp after the builder pause is lifted by its owner. See [handoff](HANDOFF.md) for ordering. Keep the 500 per day target open.

## December 21 at 09:12 UTC · Review recovery candidate

In an isolated copy, the scheduler skipped all six duplicate scans with a lock held and a stale, unreadable or malformed heartbeat. An expired owner released a real file lock, then the next due tick invited one replacement. Three consecutive empty timeouts suppressed both the scheduled and detached starts until a manual pass. Tests used fixture subprocesses and a shortened timer. No production review throughput claim follows. See [the decision log](DECISIONS.md) for limits and rollback order.

## December 21 at 09:00 UTC · Supervised delivery and held reviews

[Two adjacent days](docs/BASELINE.md) show 13 to 29 verified closes. Median step time fell from 46 to 30 ms while p95 rose from 7.441 to 11.102 seconds. Errors fell from 23 of 2,335 steps to 15 of 2,787. Both days had zero autonomous launches, stalls and launch retries. Retry rates and tokens per verified result cannot be estimated. The 500 per day target requires 17.2 times the latest supervised count, with autonomous throughput still unmeasured.

The T-13206 fixture identified a full review-history scan per held lane even after JSON caching. Grouping references by task cut warm stall report time by 55% in one paired workload. Reading the commit and time together saved another 47 Git processes in that fixture. Neither change is reflected in the live day counts. Five tests passed with the original pytest filter. [Decisions](DECISIONS.md) includes rollback and measurement limits.

## December 21 at 08:49 UTC · Review candidate and task checks

The [queue selection benchmark](docs/BASELINE.md) took 90% less elapsed time for the same 181 methods. The 14-task delivery check passed 282 tests with no skips. A shared runner result is diagnostic. T-5090 still depends on T-5007, T-5086 and T-5087, T-5092 follows it, then T-5095 through T-5097 can be reviewed together.

T-7658 now reports audit costs by reviewer, including retries. Both cases in the requested pytest filter passed with synthetic usage. No live dollar reduction is established. T-3781 saved 32% in bytes per displayed lead and increased total bytes by 8.8% on simulated starts. It has yet to demonstrate fewer characters at equal or better use over real sessions. See [the tradeoffs and undo order](DECISIONS.md).

## December 21 at 08:35 UTC · Private merge and preview checks

The [paired 21-lane fixture](docs/BASELINE.md) merged every lane with 4.5% fewer Git starts. The measured 1.5 seconds saved is small relative to 95.7 seconds remaining. Three redundant checkout paths accounted for all 105 removed lookups. The next measurement should separate the cost of 88 CLI starts from actual Git work.

The new historical landing report preserves cleanup holds and offers an inspection command only for a plausible pending delivery. Removal, recovery and registration inspections invoked seven maintenance or job calls across three regression cases before the dispatch fix and zero afterward. Map suggestions name inline Rust tests and declared HTML generators without conferring proof. Both tickets still need review, and neither original request gets completion credit from these checks. [Decisions and rollback](DECISIONS.md) cover each change. The separate release run tests the earlier frozen tree.

## December 21 at 08:11 UTC · Independent release result

**Release blocked.** The independent uncached run on `24e91f48602c` exited 1 after 38,604 tests and 6,756 seconds. All 64 failing groups returned exit 0 together in a second layout, but that run skipped 16 checks, including browser subtests, and six other groups failed a separate preflight. Do not combine partial checks into a green full run. The [baseline](docs/BASELINE.md) gives both full verdicts and CPU costs.

We reproduced two unreliable checks. The train test lost its reuse evidence after 51 unrelated events. The transcript test mistook the word home in a masked path for a leaked user name. The repaired checks passed all 22 focused tests. Chromium selection restored the skipped browser coverage on this host, with 19 methods and no skips. The two web fixtures now close their servers. See [decisions](DECISIONS.md) for the four individual reversals.

The last reconciled inventory at 07:09 UTC found 3,702 open tasks, 897 visible in the inbox, 842 queue entries and 451 unmerged ref names. Only 168 of those names are canonical unmerged task branches. None met all return and merge prerequisites. The categories overlap. The private inventory has 6,825 distinct rows with cross-links. Recheck current task and Git identities before acting.

The latest comparable supervised day still has 29 verified closes out of 32. No autonomous launches supplied evidence of a throughput improvement, a cost reduction or stronger model answers. The latest paired numbers and the next three milestones are below. The first remains a clean exact-tree release.

## December 21 at 07:13 UTC · Release checks and recovered work

Claude's first private release check on tree `24e91f48602c` exited 1 after 38,604 tests in 2,087 seconds. One revoked-grant test failed and six hook timing limits were exceeded. Separate timing runs passed. The test passed without a lane marker and failed on the same checkout under `SAMPO_LANE_CHILD=1`. T-14752 now has eight passing permission tests under that marker in a private candidate. The independent uncached suite is still running. No release credit.

The same release tree produced three failures and one error across seven brief-read tests in a restricted runner and passed all seven with a private filesystem root. The exact fixture file was readable in both. Opening `/` for directory reads failed with `EACCES` in the first. See `native-464-results/logs`. Neither comparison replaces the full check.

The private delivery and card changes cover checked report submission, role inventory, lease handling and nine of thirteen T-6815 requirements with focused evidence. Model exams and broad card QA remain separate. See DECISIONS for reversals. The cache experiment in docs/BASELINE.md reduced incremental bytes by 94.1%. Throughput and model quality under load remain unknown.

## December 21 at 06:40 UTC · What reached the release checks

The integration owner independently replayed the 91 release commits and all 36 follow-ups. Every recorded group tree matched. Release checks are on tree `24e91f4860`. The separate follow-up tree `c94d0f9630` passed 886 service and parallel tests in 1,256.9 seconds at a 63% cap on one core, using 677.7 CPU seconds. That selection excludes the new review corrections.

| Held recovery windows ending at 06:40 UTC | December 20 | December 21 |
|---|---:|---:|
| Verified closes / total | 12 / 17 | 29 / 32 |
| p50 / p95 logged tool steps, ms | 46 / 6,039 | 32 / 12,594 |
| Tool error rate | 1.02% | 0.50% |
| Stalls / autonomous retries / launches | 0 / 0 / 0 | 0 / 0 / 0 |
| Retry rate per launch / tokens per verified close | undefined / unknown | undefined / unknown |

The median fell 30.4%. The 95th percentile rose 108.5%. Long verification commands account for 8,819 seconds in the later window. With dispatch held, these numbers describe supervised recovery. A sustained 500 per day still requires 20.83 unique verified deliveries per hour. See the [baseline](docs/BASELINE.md) for coverage and replay.

**Measured corrections.** A private transfer interrupted after commits 1 and 36 left a stale marker in the first rehearsal. Repeating it with the fix yielded 36 exact commits, no duplicate and no leftover marker. A two-process runner check observed one private Rust build target. Twelve edits to a synthetic test index wrote 93.7% fewer bytes and used 40.9% less CPU in that component. The earlier full run spent 15,277 of 15,347 CPU seconds in class jobs. At 3.35 cores, reaching 30 minutes would allow only 6,030 CPU seconds. The cache result alone cannot close that gap.

The [decision log](DECISIONS.md) details per-fix rollback, including the automatic-proof regression, the interrupted retry and the rejected library staging trial. The next three [milestones](docs/ROADMAP.md) are an exact-tree release, one authorized supervised delivery and a measured unattended day. No new model quality, autonomous throughput or cost-per-task result is available.

## December 21 at 06:09 UTC · Full check and follow-up tests

The previous private full check on `bfe528b566` failed after 7,819.8 seconds with 42 failing classes. A corrected check on tree `24e91f48602ccfc4e23e73b6c0250b1a47adf5ee` started at 05:56:35 UTC. No verdict at this snapshot. The early full run required 15,347.3 CPU seconds. Doing that same work in 30 minutes requires at least 8.53 fully utilized cores. A 3.35-core limit imposes a 76.4-minute lower bound even without idle time. The 30-minute target requires less work or higher effective capacity when authorized.

The next private group covers a measurable cost in split Rust tests, incomplete repository checks and test order dependence. The same two classes used **279.8 → 141.4 CPU seconds** with automatic build reuse, a 49.5% reduction across runs with different CPU quotas. Wall time rose from 247.1 to 254.2 seconds. Both ran 49 tests with two skips. A separate equal-quota configuration trial cut wall time to 114.8 seconds. Neither measures a full-suite speedup. The [baseline](docs/BASELINE.md) separates the comparisons and [decisions](DECISIONS.md) give reversals.

The 17-item Sampo close audit passed at 05:42 UTC. Fourteen items were done. Three had individual explanations, including missing caller evidence for T-12707, incomplete figure coverage for T-10830 and unattributed edits on T-5050. T-14733 still requires two actual closes. No task was closed by the audit. At 06:04 the open index still contained 3,695 records. Continue with the corrected release check, coordinated review of the bounded proof and transfer changes, then a supervised builder trial when authorized.

## December 21 at 05:26 UTC · Supervised throughput and verification cost

| Measured per 24 hours ending at 05:15 UTC | Dec 20 | Dec 21 |
|---|---:|---:|
| Unique verified closes / all closes | 10 / 15 | 30 / 33 |
| Closes without strong evidence | 5 | 3 |
| Autonomous launches / verified from those launches | 0 / 0 | 0 / 0 |
| Timed tool steps | 2,138 | 2,658 |
| Step p50 / p95 in ms | 46 / 5,682 | 35 / 16,572 |
| Timed tool errors | 23 (1.08%) | 13 (0.49%) |
| Steps of at least 10 seconds | 76 | 170 |
| Recorded launch retries / stalls | 0 / 0 | 0 / 0 |
| Retry and stall rates per launch | Undefined | Undefined |
| Tokens per verified result | Unknown | Unknown |

Verified closes tripled during supervised recovery. Median step time fell 24%, while p95 reached 2.92 times its previous value. Timed failures fell by 0.59 percentage points. Long verification calls accounted for 8,943 of 21,353 summed seconds in steps lasting at least ten seconds, compared with 207 of 4,198 earlier. These totals include overlapping work. Neither window contains a builder launch. The later count is 6% of the 500-per-day goal and provides no evidence of unattended throughput. [Measurement instructions](docs/BASELINE.md) give the windows and denominators.

At 05:18 UTC the Sampo index had 3,695 open records. Of those, 1,638 were captured, 1,590 planned, 233 active, 138 blocked, 70 verifying and 26 deferred. The 891 visible inbox entries were all captured. They overlap this index. The batch view reported 2,630 work units and 225 batches with no circular waits. The merge cache at `e90dd8eafe` counted 140 tips ahead and 84 clean candidates. Among the clean candidates, 61 had no return, 13 had a stale return, nine had a return and one was reviewed. None had current clean acceptance. A clean diff is insufficient for landing.

Of 506,596.88 CPU seconds in 816 recorded test invocations, 19 whole suites used 322,526.29 and hunk checkouts used 114,841.24. These disjoint groups total 86.33% of recorded test CPU. A failing reversal can demonstrate coverage, so the 466 raw non-successes are unsuitable as an agent error count.

### Controlled changes outside the release

* Reversing one reconstructed T-6673 edit with the same six classes and copied control cache gave a median of 37.1 seconds before reader prioritization and 5.2 seconds afterward. Median CPU fell from 23.9 to 3.1 seconds and Git launches from 3,425 to 30. All six alternating trials caught the same class twice. See `ablation-377-results`. The 7.1× speedup covers this one reversal.
* A four-job dispatch simulation used a 600 ms worker response and two 40 ms observations of the first job. Three paired runs with a confirmed failure had medians of 600.5 ms before the local start and 82.4 ms afterward. The no-failure control cost 603.4 and 640.8 ms. All four jobs ran in both controls. See `proofwindow-396-results/latency.py`. Real gains on a full proof remain unknown.
* The transfer preview reconstructed the expected tree for six real bundles and 16 commits in 4.91 seconds before the private-term check and 4.993 seconds on `583151e52d` with the check. Each used a 31% CPU quota and wrote no destination changes. See `real-398-results` and `real-407-results`. These single observations establish replay correctness. The new CLI passed the interruption, refusal, scope, message and timestamp tests in disposable repositories.

The next three milestones are to verify the integrated corrections, time a supervised delivery with unchanged proof obligations, and observe a full unattended day. The first milestone includes checking the destination tree after each transfer. The operator hold stays in place. See [decisions and rollback](DECISIONS.md) and [remaining gaps](GAPS.md).

## December 21 at 04:23 UTC · Where verification time went

T-6673 closed at 04:21:23 UTC. Its scratch checkout recorded one unchanged pass and 26 red reversal runs in the interval ending at 04:21:19. They cost **11,274.21 CPU seconds** and 3,244.4 summed runner seconds. The median reversal took 131.75 seconds. This supersedes the earlier partial count below. The 27 runs executed 8,736 tests, reused 23,787 cached tests and spent 1,353.4 wall seconds with at least one job waiting. Other jobs can run during a wait. The separate accounting log rounds wall durations differently and sums to 3,244.9 seconds. See `metrics-359/proof6673.json`, `cost-360-results/closed6673.json` and the T-6673 close record.

At this single batch's cost, the absolute ceiling on 16 logical CPUs is about **123 such proofs a day**. That assumes 100% utilization without any other work. A system delivering 500 per day has only 2,764.8 CPU seconds per delivery on average. A viable mix requires cheaper small changes, reuse of checks on exactly matching inputs and grouped review before a full release check. The historical batch alone consumed 4.08 times the per-delivery budget. Do not extrapolate this batch to all tasks.

For the day ending at 04:00 UTC, 21 different whole-suite trees used 65.86% of recorded test CPU. Hunk checkouts used another 21.21% and none were whole runs. Together they accounted for 87.1% of recorded test CPU. See [the separate cost window](docs/BASELINE.md). Cutting one average full run would free about 16,821 CPU seconds. The saving requires one shared final tree and verification on that exact tree. A new final tree still needs fresh evidence.

The private runner passed 541 checks. The cost report passed 68 focused and 137 repository checks. T-14738's unreachable fixture went from one of five functions listed to all five. T-14739's two-job check passed 30 tests including child descriptor handling. The combined guard, wiring and repository check passed all 279 tests. An independent stop-on-failure fixture on the new runner reproduced an interrupted first failure being reported as proof. All five interruption and confirmation cases passed after the change. No retained evidence establishes that this interruption happened on T-6673. These are candidate results. The full check begun at 03:34 UTC covers the earlier tree only.

## December 21 at 04:06 UTC · What one expensive close costs

T-6673 ran a control and at least 18 separate reversals on the current trunk. The first 19 runner records through 04:03:47 UTC account for **7,903.77 CPU seconds and 2,198.9 elapsed seconds**. The control ran 854 tests and reused 1,248. The next 18 runs executed 5,466 tests, with median elapsed time 126.25 seconds and a range of 39.6–229.4. These are individual reversals on different inputs. They do not count as 18 retries of the same failure or 18 deliveries. This partial close gets no delivery credit.

If every task cost this much, even 16 fully occupied logical CPUs would cover at most about 175 such proofs per day before development, review or contention. At 500 per day, the entire CPU budget would be 2,764.8 seconds per delivery. This large historical batch alone used 2.86 times that allowance before completing. Its cost does not describe a typical new task. Check both the work mix and throughput of independently verified results after authorized resumption.

| Private measurement | Before | After | What was held constant |
|---|---:|---:|---|
| Discovery on the ten named proof modules | 10.51 CPU s | 2.42 CPU s | 337 classes, identical 2,103 methods and 94 whole-class jobs in the initial paired comparison |
| Input matching on `c36d2df6de` | 39.93 CPU s cold | 0.485 CPU s median warm | Identical selectors and newest input hashes across four fresh processes, 1,819 blobs, 1,339 copied records |
| Total setup in that comparison | 42.55 CPU s | 2.24 CPU s median warm | Includes discovery, the new loader regression and cache checks. No class execution |
| Worst slot wait in a 90-job scheduling fixture | 629 ms | 2.8 ms | Three trials per condition, real slot locks, 20 ms simulated work, four slots including one reserve |
| Elapsed time for those 90 jobs | 668 ms | 650 ms | Same three trials, median completion time |
| Recorder fixture under inherited Git overrides | 38 failing cases | 62 tests passed | Same overrides, new negative control and unchanged production recorder |

The private HOME and runner differ from the source of the copied cache. Zero green rows matched. The warm comparison measures avoided parsing on misses. It does not measure a live close speedup. Source edits, interpreter changes, runner changes and cache resets still cost work. The new runner needs fresh checks on the integration tree.

Evidence paths are relative to the private records folder. See `metrics-359/first19.json`, `hunktrial-334-results/list6673`, and `records/{select351old,select351new,replay355fixed,bench357,base354recorder,record356green}`. Reproduction and rollback decisions are in [DECISIONS.md](DECISIONS.md). The next three milestones remain reliable verification, one supervised delivery and an unattended day as defined in [the roadmap](docs/ROADMAP.md).

## December 21 at 03:15 UTC · Supervised progress and outstanding checks

| 24 hours ending at 03:15 UTC | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified deliveries / distinct closes | 9 / 14 | 28 / 31 |
| Weak closes excluded | 5 | 3 |
| Timed Sampo tool steps | 2,116 | 2,093 |
| Step p50 / p95 in ms | 48 / 5,682 | 45 / 27,635 |
| Timed step errors | 21 (0.99%) | 11 (0.53%) |
| Steps of at least 10 seconds | 76 | 167 |
| Worker starts / retries / observed stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Worker retry rate | Undefined | Undefined |
| Tokens per verified delivery | Unknown | Unknown |

The two adjacent days had 19 more verified closes, a 3 ms faster median and a 21,953 ms slower p95. Every verified close lacked a worker launch in its window. One additional close moving into the later window and three moving out explain the change from 30 to 28 since the 02:15 cut. See [the measurement method](docs/BASELINE.md). These counts cannot establish the autonomous rate or cost of 500 daily verified deliveries. The scheduler remains paused.

The full check of `e90dd8eafe` ran 38,424 tests in 1,950.4 s, using 16,928.97 CPU seconds and 571,275 Git starts. Three tests in two classes failed. No jobs went unstarted. All three passed twice in isolation. A separate health check failed on an index 102 bytes over budget. The next check passed after a fresh doctor run on the same source, reusing the accepted suite result. Only one full execution took place on this revision. The earlier three failed classes on `01f0924449` stayed green. See [the diagnosis](docs/DIAGNOSIS.md) and [decisions and rollback](DECISIONS.md).

The first close pass finished T-14731. A stale acceptance command and missing operational evidence blocked T-14730. Four others required fresh audits, including a scope explanation for T-12707. These were refusals before tests. None of the five gained credit from the shared check.

Private measurements used the same cases on both versions. A write-safe checkpoint lookup used 52.085 instead of 98.78 median CPU ms, down 47%, over ten alternating pairs of 11,123 synthetic briefs. Elapsed time fell from 319.21 to 195.97 ms under a 28% CPU quota. The experiment measured selection under lock only. In seven disposable merged-lane settlements with no scope, the new code removed all 52 Git calls inside the lock. For 20 steps it saved 19 of 21 brief writes and left zero writes on unchanged retry. Scoped checks and the criterion run on retry remained mandatory. No live savings have been measured. The next milestones remain release verification, one authorized supervised delivery and a measured unattended day as set out in [the roadmap](docs/ROADMAP.md).

## December 21 at 02:37 UTC · Delivery and release status

| 24 hours ending at 02:15 UTC | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified deliveries / distinct closes | 6 / 11 | 30 / 33 |
| Weak closes excluded | 5 | 3 |
| Timed Sampo tool steps | 2,101 | 2,075 |
| Step p50 / p95 in ms | 48 / 5,682 | 45 / 25,444 |
| Timed step errors | 21 (1.00%) | 11 (0.53%) |
| Steps of at least 10 seconds | 75 | 160 |
| Worker starts / retries / observed stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Worker retry rate | Undefined | Undefined |
| Tokens per verified delivery | Unknown | Unknown |

Supervised verified deliveries increased by 24. The median fell by 3 ms, while p95 rose by 19,762 ms and the timed error rate fell by 0.47 percentage points. Verification commands accounted for 45 of 160 long steps in the second window. No launch cohort was available to measure autonomous throughput, cost or model improvement. The 500-per-day goal remains unproven. See the [measurement definitions](docs/BASELINE.md) and [queue breakdown](docs/LANE_REVIEW.md).

The first combined full check finished at 02:21 UTC after 1,708.8 s and 38,429 tests. Three classes failed. No dependent finishes followed. Three repairs passed 100 focused tests in 52.8 s and landed through `e90dd8eafe`. The integration owner reported 63 tests executed on the destination and a green targeted result. The next full check started at 02:34:57 UTC. The status at this snapshot is pending.

| Additional private work | Measured result | Limit |
|---|---|---|
| Six plan and accounting fixes | 61 rows became eight distinct checks. The combined run in `records/economix315` passed 242 tests. | Old plans are unchanged. Reattribution of cost saves no tokens by itself. |
| Nine command, checkpoint and night changes | 111 wiring tests, 107 combined checks and 88 nightly tests passed. A separate real export trial ran 33 tests in 62.4 s. | Cases overlap. Night activation remains off. The diagnostic supplies no release proof. |
| Four check visibility and test isolation changes | The combined source passed 249 tests in 108.2 s. After correcting PID mapping, 88 focused tests passed. | The final PID change affects the observer only. Local marker counts cannot measure suite completion. |
| Private build storage | Recovered 9.27 GiB from 29 disposable worktrees with restore entries. | Git refs and other files retained. No managed repository involved. |

Next are full verification and eligible finishes, one supervised end-to-end delivery and a measured unattended day. The [roadmap](docs/ROADMAP.md), [handoff](HANDOFF.md) and [per-change rollback record](DECISIONS.md) give owners and stop conditions. No scheduler restart, paid model test or push occurred.

## December 21 at 01:50 UTC · Integration update

The first nine repairs and the next 75 are on the local integration branch. All 75 intermediate source trees matched the recorded replay, including a manually committed change after a lock conflict. The integration owner added the changelog at `01f0924449`. At this snapshot the full check and six dependent closes were still pending. The foreground rule lifted normally. No change was pushed.

The integration owner has three further private bundles. Each has the same prerequisite `3398b5de80`. Each group's commits applied cleanly in sequence on the new trunk, including a combined reversal back to the source tree.

| Candidate | Evidence | Result |
|---|---|---|
| Seven review corrections | `records/review306native` | 78 tests passed in 75.0 s. A real account pause now reaches the isolation test. A charge arriving during a transient measurement stops a launch. |
| Five app-limit and timeout corrections | `records/cap307native` | 78 tests passed in 61.3 s. An active limit stops a new full suite before any gate unless explicitly requested. |
| Ten worker and batch changes | `records/combined299`, `records/combined300` | 254 checks on the earlier combination and 153 on the worker follow-up. The detailed selections below overlap. |
| All 22 together | `records/combined308` | 74 interaction tests passed in 129.6 s, 24.9 CPU seconds at a 20% single-core limit. |

These runs count no new task deliveries. The latest adjacent 24-hour comparison remains 6 to 30 verified supervised deliveries. The step median fell 11 ms and p95 rose 23,254 ms. Token cost is unknown. No autonomous delivery gain has been established. The next milestones are full verification and independent closes, one supervised end-to-end delivery, then a measured unattended day. See [the handoff](HANDOFF.md), [the roadmap](docs/ROADMAP.md) and [rollback decisions](DECISIONS.md).

## December 21 at 01:34 UTC · Why the check missed its deadline

The first full suite on `66a11714ee` hit its 3,600 s timeout. It did not produce a complete verdict. The integration owner stopped the local-only retry before a verdict. The lead and verifier shared a quota of 25,000 µs per 100,000 µs, or **0.25 CPU**. At 01:25:38 the verifier had used 21.9 CPU seconds and waited 146.9 seconds to be scheduled. This accounts for most of that sample. A load reading for the entire 16-thread machine hid the restriction.

Sampo's own watcher enforces the operator's 15% foreground rule. It recognized the lead but overlooked the Python test runner. That made a full suite look like an idle session. The first run's join markers also show a sharp slowdown near the start of the foreground application. A sample of classes first claimed from minute 20 through minute 25 included 570 green local markers. The interval from minute 30 through minute 35 had 17. Remote successes leave no equivalent local green marker. These samples cannot establish how much time each factor cost on the first run. The partial output and worker history do not prove worker failure.

| Private change | Measured result | Evidence in the private records folder |
|---|---|---|
| Watcher accounting | At 15% of 16 CPUs with one small peer, the simulated full suite gets 2.15 CPUs instead of 0.25. Total budget stays 2.4. An expired transient scope generated zero further restore calls over three ticks. Six such missing scopes existed in the live record. | `records/quota295green`, `records/expired296green` |
| Timeout reporting | Three cap transitions tested. One attempt and no false pass for each. An internal 124 with the outer deadline off used to raise a formatting exception. It now keeps the child result. | `records/notice297green`, `records/unlimited298green` |
| Worker deadlines | Six classes reported as worker exits 137 and one separate suspect class all passed locally, 10 tests in 5.9 s. The change treats a suite deadline kill as incomplete. 490 tests passed in 169.8 s with the patch on the second integration candidate. | `records/fallback291`, `records/time292wide` |
| Worker selection and transport | Two eligible workers projected 3.93 s and 1.47 s for the fixture. The scheduler now picks the faster one. On repeated immediate refusals with a 2 s budget, the simulated transport went from 12 calls in 15 s to three in 0.75 s. No speed claim for real machines. | `records/race293green`, `cap-294-results/NOTES.md` |
| Batch publication | Three fixture lanes through one combined gate. Stale, incomplete and changed review cases refused. 1,271 tests passed in 1,266.3 s. | `records/union289wide` |
| Sweep dispatch | Six sites in two separate briefs. After the two examples, four remaining sites replayed without model calls. A glob selecting no text used to pass the zero-site check and now fails. 453 tests passed in 172.8 s. | `records/brief290wide` |

On private commit `02c6d1336b`, the first 13 changes together passed all 254 selected tests in 291.8 s with a quarter-core budget. The next patch closed a scheduling gap. Of 386 stored worker-only records, 127 named methods, including 37 worker and class pairs with no whole-class record. Some may be stale. The original fixture failed three routing decisions. All 95 focused tests passed on `50b0ac7b87`. See `records/combined299` and `records/scope300green`.

These measurements are separate and test selections overlap. Keep the operator rule active. Full integration, three paired local and distributed checks for T-11383 and a clean unattended trial remain outstanding. No private run advances the verified delivery count. See [the previous daily comparison](docs/BASELINE.md), [the operator commands](docs/SAMPO_MAP.md) and [per-change reversals](DECISIONS.md).

## December 21 at 01:07 UTC · Privately tested batch recovery

The scheduler is still held. The measured delivery rate and step percentiles below remain the last paired observation. No live task was started, closed, approved or credited by these tests.

| Work | Observed before | Private candidate | Verification |
|---|---|---|---|
| T-8682 checkpoints | Preview and bulk edits only. Three CLI cases failed at argument parsing. | One local queue per host and rule with 15-minute claims including clock allowance. No implied task completion. | 2,456 tests passed in 749.6 s across `test_batch test_lanes test_batch_edit test_live_map_coverage test_cli`. |
| Interrupted work | No durable site checkpoint available on the starting tree. | One abrupt child exit after an edit, one unverified edit resumed, zero repeated edits, zero new claims across 20 further pulls. | Standalone crash harness under `sites-285-results/worker_crash.py`. |
| Queue storage | No comparable prior run. | 500 synthetic sites, 1,001 operations in 3.307 s, 138,478 bytes of state. | `records/crash285/log`. Includes persistence. Excludes scanning, models, proof execution and integration. |
| T-8680 ordinary host credit | Six ownership and blocked-state assertions and one stale host assertion failed. | All refused before any member credit. Interrupted legitimate settlement still resumes. | 325 tests passed in 175.7 s, including `test_run_batch` and `test_lanes.BatchTasksPerWorker`. |

The evidence lives in the private records folder. The crash simulation uses a real process exit and a controlled lease clock. It demonstrates recovery at the queue boundary only. The linked worktree and command proof tests are separate. A full automatic dispatcher, final integrated checks and the long unattended trial are still outstanding.

Revert the destination equivalents of `08d77c9f14` and then `1894515fc6` to withdraw site claims. Keep the state files. The separate ownership check is `3dd25ee678`. See [the decisions](DECISIONS.md) and [the operator example](docs/SAMPO_MAP.md).

## December 21 at 00:36 UTC · Review corrections and an actual CPU failure

The first nine changes reached `foreman/build` at `66a11714ee` including the changelog. The next 56 and 19 review corrections are private. The destination check was still running at this observation. No autonomous run started. The release checks below measure isolated behavior. They cannot explain the change in supervised throughput.

| 24 hours ending at 00:20 UTC | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified deliveries / distinct closes | 6 / 11 | 30 / 33 |
| Weak closes excluded | 5 | 3 |
| Timed tool steps | 2,002 | 1,945 |
| Step p50 / p95 in milliseconds | 48 / 5,141 | 37 / 28,395 |
| Timed step errors | 21 (1.05%) | 11 (0.57%) |
| Steps of at least 10 seconds | 62 | 162 |
| Worker starts / retries / observed stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Worker retry rate | Undefined | Undefined |
| Tokens per verified task | Unknown | Unknown |

Supervised verified output rose by 24. The median step fell 11 ms and p95 rose 23,254 ms. The [two-window baseline](docs/BASELINE.md) shows the longer tail and failure costs. The 500 per day target is still 470 above the current count. Autonomous throughput, model quality and cost per verified task require new evidence.

**What changed in testing**

* A failed second proof kept one of three pieces proven, the surviving change and the remaining unchecked piece. Five combinations of held, range, shape and evidence checks now identify omitted tests. Two hidden support import failures that previously earned proof now leave the result inconclusive. The check covers direct imports in a top-level error handler. It cannot establish all dynamic imports.
* Conflict resolution requires a version and refuses protected plugin edits even through the Smith caller. A parent link or changed bytes detected after the lease check prevents the final write. Three launch failures still escalate. Resource exhaustion can recover once after an hour. One pool simulation used to report success after six refused starts. It now returns a refusal on the first attempt and drains workers already admitted.
* Cold routing fell from 32.267 to 24.709 CPU seconds and 33.168 to 25.408 elapsed, about 23% in this pair. All 11,606 independent answers agreed. The test limits and hardware selection rules are unchanged.
* The private replay selected the expected additional tests for T-14678, T-12707 and T-10830, with no unrelated test selected for T-6673. These are selection checks. Real closings and original acceptance requirements are outstanding.

**Verification and rollback**

The six required fixes passed 101 combined checks. The full worker-pool suite passed 793 on the preserved pool files, and 533 CLI, live map, hunk and selection tests passed before the last four review adjustments. A later 269-test group had three skips. All five offline release checks passed after exposing installed Ruby and Rust tools to the isolated home. The PostgreSQL migration remains untested here. All 204 worker routing tests passed on `3398b5de80`. The optional npm diagnostic passed eight tests separately. These groups overlap. The [environment gaps](GAPS.md) still need independent confirmation.

The scratch replay applied and reversed 75 commits after the nine already landed. Its destination tree before new release notes was `5fd04725d4d1d99ad510cae9d7cec089fe81549a`. Merging the final tip in one step would conflict in four tests. Use the [ordered handoff](HANDOFF.md) and [per-change reversals](DECISIONS.md). Keep the separate packaging diagnostic outside the train unless reviewed.

**Next three milestones**

1. Gate the integrated changes and retry the held proofs once their inputs have changed. Verify the high-impact train tasks in [lane review](docs/LANE_REVIEW.md). There are still 3,692 open records including 882 visible inbox items.
2. Once the hold is lifted, measure one supervised builder through independent review, merge and verified delivery. Do not count a launch or an administrative transition as output.
3. Run the [unattended capacity trial](docs/ROADMAP.md) for a full day. Record actual model usage and resource pressure with the verification and stall counters. Stop on a false completion, a repeated unresolved failure or sustained pressure.

## December 20 at 23:45 UTC · Measured recovery and a combined candidate

Verified supervised deliveries rose from **6 to 29** in adjacent 24-hour windows. Distinct closes rose from 11 to 32. Tool-step p50 fell from 47 to 43 ms and p95 increased from 5,329 to 33,577 ms. Timed errors fell from 21 of 1,979 (1.06%) to 11 of 1,748 (0.63%). Both windows had zero worker launches, retries and observed worker stalls. The worker retry rate is undefined and tokens per verified task are unknown. See the [measurement methods and limitations](docs/BASELINE.md). These windows predate integration of the private candidate.

**Cost.** One failed T-6673 close used 944,216 Git starts in the control and fifteen reversal runs. A smaller historical replay used 30% less CPU after prioritizing literal filters. Two guard classes ran about 47% faster. Three changes inside the 21-lane train eliminated 840 of 7,950 Git starts. Whole-train time showed no clear improvement. The printed red results include exceptions from broken reversals, so keep the independent behavioral and release checks.

**Sweep and proof.** The same Sampo task index produced 40 runnable candidates in 40 slots, up from 32. In a two-task fixture the earlier sweep closed a deferred item. The repair left it alone and verified the next task. A bounded caller search now detects both changes in the deferred and batch proof fixtures, up from one. These changes have no measured live throughput effect yet.

**Dispatch and restart.** Two racing ticks consumed one ready slot twice. In another replay a failed launch consumed the sixth and final daily start. The new scheduler reserves once and refunds failed launches. Nine fresh interpreters confirmed that three matching failures hold the affected task, record one event and let another task start. Recovery now keeps valid workers despite malformed planning history. The reporting change restores 26 deferred tasks to the census. See [diagnosis](docs/DIAGNOSIS.md) and [the audit of 330 consolidated tasks](docs/LANE_REVIEW.md).

**Release state.** The private branch `repair/sampo-map-263` contains 65 commits on `221cf36a6f` through `f70ed381e0`. A dry merge with `1874eab2ef` preserved the single extra changelog entry. The proof branch passed 210 targeted and 298 CLI and live map checks. The complete `test_serve` suite passed 790 tests in 394 seconds on `bffb8cb4ec`, the separate handoff repair. A later combined run lost its import paths during a process restart. After isolating that test class, the final candidate passed 485 checks in the same order with the picture tests added, in 150 seconds. These overlapping runs cannot be summed. The destination needs a full release check. The [plan](docs/FIX_PLAN.md) and [decision record](DECISIONS.md) describe individual changes and rollback. Before integration, omit any unit that did not pass review and rerun tests. After integration, revert the corresponding destination commits in reverse order on a repair branch. The private index `series-260/full-commits` lists them in order. Do not replay earlier bundles on top of this one.

**Remaining work.** The snapshot had 3,693 open task records including 882 visible inbox entries. None of the 84 clean ahead lanes carried current acceptance. [Lane reconciliation](docs/LANE_REVIEW.md) explains why matching commits alone do not settle the old tasks. The next three [milestones](docs/ROADMAP.md) are an integrated release with fresh proof, one supervised intake-to-merge trial after the hold, and a full day of measured unattended operation. At 500 per day the system needs one verified result every 172.8 seconds across all workers. The current supervised count is 471 short of that goal. Autonomous throughput remains unmeasured.

## December 20 at 22:30 UTC · Quicker proof retries in private testing

The [adjacent daily windows](docs/BASELINE.md) recorded 0 then 32 verified supervised deliveries out of 0 then 40 closes. Timed step p50 / p95 shifted from 46 / 5,329 ms to 44 / 30,991 ms. Timed error rates were 0.97% then 0.69%. Both windows had zero worker launches, retries and observed stalls. Worker retry rates are undefined. Token cost per delivery is unknown. Eight weak closes and the lack of an autonomous run remain open. There is no evidence yet for 500 verified tasks per day.

**Proof changes.** Replaying 13 Sampo tasks preserved all 125 runnable changes. The first selection used 1,503 Git calls versus 2,784, a 46.0% reduction. CPU fell 4.6% in this sample. Different cores and competing work limit that comparison. On the candidate, forcing a second selection required 20.968 seconds in total versus 327.451 for the first, a 93.6% reduction. The check includes attribution but excludes the test commands. It cannot be applied to the entire pipeline. The [outlier check](docs/BASELINE.md) covers a slower first read whose ordering reversed under repetition.

**Merge and intake.** Recovered T-9706 from its paused tree. A matching owner who is demonstrably finished no longer blocks the merge. The lease stays in effect on unreadable recovery history. The combined private source tree `edebf9e01ac676a6c11510987f4ab4816260516c` passed 474 CLI, mapping, proof and lease checks plus 197 repository and bus checks without skips. The list in [lane review](docs/LANE_REVIEW.md) covers 35 distinct checks on six captured requests against the actual trunk snapshot. The six lack recorded acceptance criteria. No status was advanced.

**Release.** Apply the [two review units](docs/FIX_PLAN.md) after the pending corrections and a fresh integration gate. The proof commits are `c67d92c292` then `abab4fbf3d`. The lease commits are `c137aaac33` then `2301e4c522`. For rollback, omit the relevant unit or revert its destination hashes in reverse order as described in [decisions](DECISIONS.md). The next three [milestones](docs/ROADMAP.md) are release verification, a controlled intake-to-merge run, and a full day of unattended measurement. There are still 3,703 open Sampo records and 168 distinct local task branch tips outside trunk. Neither count represents merge-ready work.

## December 20 at 22:15 UTC · 32 verified deliveries and the corrected release candidate

[The adjacent days](docs/BASELINE.md) recorded 0 then 32 supervised verified deliveries, 0 then 40 closes, and no worker launches or observed stalls. Eight closes lack strong evidence. Timed tool p50 / p95 rose from 39 / 4,366 to 44 / 30,345 ms. Errors fell from 0.85% to 0.69% of timed steps. Worker retry rate is undefined and tokens per verified delivery are unknown. The 3,703 open records include 882 visible inbox entries. A sustained 500 verified results per day would require 20.83 per hour. The paused data cannot establish a worker rate.

### Candidate results and rollback

* The corrected six through `f8e5e9b1d3` address the worker pool regression, clean serial refusal, chained exceptions, joint proof limits and compiler failures. With the isolated routing fixtures in 105, all 787 worker tests passed in 720.5 s. The six alone completed a separate group of 672 tests with three unavailable-tool skips. All five release cases passed when Ruby and Rust were available. The [coverage note](GAPS.md) lists the remaining environment differences.
* In [ten paired trials](docs/ROADMAP.md) with precise synthetic hints, median per-pair savings were 44.18% CPU and 50.22% wall. Wrong priority raised CPU 22.42%. The measured 104 was withdrawn after the list check caught a late slice. Replacement 104b gave identical preferences across all 1,270 current eligible briefs and all six benchmark selectors. No claim about autonomous throughput follows from this result.
* [Two missed checks](docs/LANE_REVIEW.md) have reproducible detectors. The private combined tree `4991e65e00543f7ff657a28332ea0b464f8ce96c` passed 377 integration and 75 repository checks. No arbitrary review or task closure is authorized by this result.
* Keep the primary tree under one writer. Use the [handoff](HANDOFF.md) for exact replacement files. Omit unlanded patches to roll back. On a repair branch revert the corresponding destination commits in reverse dependency order, with 107 before 102, 106 before 105 and 104b before 81 and 78. The [decisions](DECISIONS.md) cover the six. Repeat checks on the restored tree and preserve task receipts.

The next three milestones are to release and measure proof scheduling, validate supervised inbox intake and run a controlled unattended day after the hold ends. The [release plan](docs/FIX_PLAN.md) names the gates and failure actions.

## December 20 at 21:45 UTC · 27 verified deliveries and a proof repair

The latest [adjacent days](docs/BASELINE.md) show zero then 27 verified deliveries out of zero then 35 closes. Timed tool p50 / p95 rose from 39 / 4,195 to 45 / 33,162 ms. Error rates fell from 0.85% to 0.71%. There were no launches, worker retries or observed stalls. The retry rate is undefined and tokens per verified delivery remain unknown. With the scheduler held, these supervised figures cannot predict a worker day. The backlog has 3,706 open records.

The [T-12707 failure](docs/LANE_REVIEW.md) showed an existing test could catch a change the edited tests missed. Private commit `b20ade2034` can add those linked classes once when the full fallback exceeds its budget. The original selection remains in the proof. It found one relevant class in 60–76 ms. On the original code revision the three selected tests failed twice under reversal and passed before and after. The real close remains the acceptance test. A small separate fixture exercised the full proof procedure. The complete copied repository stayed blocked by the command guard. The private patch passed 566 checks. Revert that commit or its adopted equivalent to remove the fallback. The next milestones remain integration, measured agent quality and controlled restart.

## December 20 at 21:32 UTC · 25 verified deliveries in the last day

The [two adjacent days](docs/BASELINE.md) show 0 then 25 verified deliveries. Eight of the 33 most recent closes lack strong evidence. Timed tool p50 / p95 rose from 39 / 4,168 to 45 / 33,226 ms. Timed errors fell from 0.84% to 0.71%. Both days saw zero launches, retries and observed stalls. Tokens per verified result and the worker retry rate are unknown. T-14679 landed locally after 279.7 seconds. All 25 verified deliveries were supervised. The current count is 5% of the 500-per-day target. There are 3,708 open records, including 1,638 captured.

### New private changes

* Read-ranges returned correct headings and lines in 100 of 100 synthetic reads, up from 60. The checker also rejected three invalid outputs it previously accepted.
* Python outlines improved from 22 to 30 correct results in 30 fixtures. Test discovery improved from 12 to 23 in 23 fixtures and rejected all four negative controls. Child CPU use in test discovery fell 41%. The median rose from 81.8 to 98.1 ms, while p95 fell from 644 to 320.3 ms.
* At `86f5e2e8b7`, the card, role, substitution and MCP suites passed 581 tests. The ten repository classes passed 75. The earlier nine test handle warnings are gone. These are 656 passing checks on a private revision, pending integration. See [decisions](DECISIONS.md) for the exact rollback order, [batch review](docs/LANE_REVIEW.md) for disposition and `series-225` for evidence.

### Next three milestones

1. Review and integrate the verified changes in order on the current build, retaining the existing independent proof and full-suite gates. Run native acceptance and record each result separately.
2. Establish which card offers lead to actual use and which improve verified outcomes. The [old paired trial](docs/LOCAL_EVAL.md) failed the quality target. Keep the affected batch open.
3. Once released for live work, validate one supervised builder with metered tokens and an independent judge. Expand to a 24-hour unattended run only after the admission and stop checks pass. A false completion or three identical failures stops expansion.

## December 20 at 21:27 UTC · Conflict resolution

Claude’s local close records show T-14721 landed after 1,384.6 seconds and T-14708 after 225.6 seconds. These checks ran on existing integration code. The [21:00 baseline](docs/BASELINE.md) remains the last full-day comparison.

The private candidate at `45c3fd3f34` stopped all seven wrong or stale writes seen in a [12-case replay](docs/BASELINE.md). It completed six unchanged scenarios immediately and six after a new scan and choice. Three protected edits continued to be refused and no longer ran a generator. The original data cannot support a claim that stale files caused all 16 early refusals.

The card and agent suite passed 561 tests and skipped one for unavailable pytest. The skipped case passed separately under isolated pytest 9.2.0. Ten repository checks passed 75 tests. The 637 distinct passing cases cover this private tree. The owner still needs to review the scope, run the integration gate and decide the historical replay gap. No live queue changes are credited to this series. Evidence is in `series-221`. For rollback revert `45c3fd3f34`, `9d7fb99d0f`, then `601de1a6b4` or the corresponding integration commits.

## December 20 at 21:00 UTC · Two real closes and the next candidate

**22 verified deliveries in 24 hours out of 30 closes.** In the adjacent earlier day the counts were zero and zero. The timed-tool p50 / p95 rose from 37 / 2,530 ms to 48 / 33,577 ms. Timed tool errors rose from 11 / 2,135 (0.52%) to 20 / 1,924 (1.04%). Both days had zero worker launches, zero worker retries and zero observed stalls. A worker retry rate and token cost per completed task remain unknown. Both days describe supervised recovery. See the [baseline](docs/BASELINE.md) for coverage and commands.

T-9589 closed at 20:57:45 UTC with all nine selected edits proven. It used 1,115.7 seconds. The older log also contains a warning about linked coverage, so retain the actual proof and its selection independently. T-14719 closed at 20:58:33 UTC in 37.1 seconds. These are different tasks. Both used the existing integration code. The next scan counted 3,711 open tasks and 168 unmerged task branches, [four with matching returns](docs/LANE_REVIEW.md).

### Changes on the private branch

| Change | Measured result or acceptance | Rollback on an adopted branch |
|---|---|---|
| 78 and 81 · T-14728 | Same confirmed failing class. Paired reversal dropped from 86.982 to 42.213 wall seconds and 72.527 to 36.636 CPU seconds. Across 3,711 open briefs, 2,853 were M or higher and 1,279 of those had criteria. The filter removed 1,428 generic preferences and retained 1,449 specific ones in 480 briefs. | Revert `f2683577a3`, then `bb89659b7f`. |
| 79 · T-4600 | Separate proof time in the close, ledger and gate report. The existing timing grouped 983.3 s of T-9589 under other. | Revert `98270657ec`. |
| 80 · T-14716 | A refused linked check reports bounded skip and expected-failure counts. The environment issue remains open. | Revert `fad8cabab5`. |
| 82 · T-14530 | Two cross-call recommendations can no longer make both outstanding requests disappear. | Revert `f92f9165e6` and retain the decision history. |
| 83–85 · T-13175 | 58 additional overdue direct captures enter consideration behind urgent requests. The report separates 855 independent overdue records from 1,358 assigned ones. The generated board displays counts and age. | Revert `641460f288`, `eaab026f1c` and `44bd40fdd2` in order. |
| 86 · T-14431 | Disclose paths missed by the existing cap, with at most ten unique examples in ordinary text. Preserve the actual test selection. | Revert `0edf09000a`. |

Use the corresponding receiving commits after a cherry-pick. No change here migrated live task state. The combined private tree `7451474c7cd916de54b0e4868c08928c445c063f` passed 594 distinct tests with zero skips. There were 382 CLI, live-map, proof and selection tests in 137.294 seconds, 137 inbox, planner and page tests in 55.239 seconds and 75 repository checks in 109.254 seconds. The first wrapper disabled simulated replies in nine daily-review tests. The inbox rerun used an isolated network namespace. Six file-handle warnings in existing CLI fixtures remain on this candidate. The separately tested cleanup is optional patch 70. Final test logs and package fingerprints are in `series-215` and its sibling `records` folder.

**Next milestones** are a measured deployment of proof ordering, a supervised builder and reviewed inbox trial, then a fully metered unattended day. The [roadmap](docs/ROADMAP.md) specifies acceptance conditions. The remaining [gaps](GAPS.md) include an environment review, the final native suite and supervised release. No unattended capacity, cost improvement per delivery or model parity is established.

## December 20 at 20:46 UTC · The held queue and seven follow-ups

**20 verified deliveries in the day ending at 20:30 UTC, against a target of 500.** The comparison day had zero. There were 28 closes, including eight without strong proof. Neither day had autonomous launches. Recorded stalls and retries were zero, the retry rate is undefined and task token usage is unknown. Timed tool p50/p95 went from 36/2,525 to 48/33,226 ms. The timed failure rate rose from 11/2,132 to 20/1,921. Nine finish refusals accounted for 766.8 s in the separate failure event log. [Baseline and coverage](docs/BASELINE.md) give the commands and denominators. This supervised recovery does not establish autonomous throughput.

The 20:45 UTC index had 3,713 open records after the new T-14731 capture. There were 168 unmerged local task references. No integration or task credit was taken for these private changes. The most recent whole run on the live build `221cf36a6f` had one red class out of 5,813. T-14731 concerns that timing failure.

| Scope | Result on private branches | How to undo after adoption |
|---|---|---|
| Named landing | 11,119 brief lookups became two in the measured selection. Median sweep selection was 82.5% faster, idle selection 84.0% faster. | Revert the equivalent of `08a6be8f1c`. |
| Foreground hand closes and stale results | Bound the wait from launch, reuse free slots and keep two old successes and a failed background handoff from being treated as fresh. | Revert `505f637e7f` before `d77659efe8`. |
| Optional timing records | Preserve the original finish result if timing or its warning fails. | Revert `8dc427ec21`. |
| History reads | Four simultaneous closes shared one read. Median cold wall time fell 71.8% in the pinned Sampo history test. | Revert `ea3f5ab3ce`. |
| Directory moves | A compatibility symlink can replace a directory when the task owns all deletions. An excluded deletion blocks completion. | Revert `6f4ab504df`. |
| Cold route test | A wall-only overrun gets one cold confirmation. Preserve both 30 s limits and require identical decisions. | Revert `f0dad4511d`. |

After the original six changes in T-14730, patches 71–75 together passed 492 finish and CLI checks, 111 landing checks and 75 repository checks. The five-task sweep at this point took 5.597 s with two fixture slots. All five reused the existing pass in 0.0 s each at log precision. The [first five-task measurement](docs/LANE_REVIEW.md) had one slot and different code, so their times are not a controlled speed comparison.

Patch 76 passed 311 checks with CLI and live-map coverage. Patch 77 passed all eight routing checks on its own. The full thirteen-commit candidate at `f0dad4511d` passed 80 targeted checks in 94.040 s. Its 5,798-class timing test observed 29.725 CPU and 33.025 wall seconds on the first sample, then an identical route list under both limits on the second. This was a real confirmation and does not establish a routing speedup. The 678, 311 and 80 totals overlap. The optional reader cleanup is separate, hence the known test reader warnings. A whole native run on the final integration tree is outstanding.

The next three milestones are to verify the selected train and reconcile linked closes, measure the first supervised builder under the existing hold and restart rules, then run the unattended day with independent quality and cost evidence once released. Preserve red runs, the older lane reviews and pending operator decisions. See [decisions](DECISIONS.md) for the experiments, assumptions and remaining risks.

## December 20 at 20:17 UTC · T-14730 verification on the six-commit branch

The private six-commit branch starts at `221cf36a6f` and ends at `7daf887628`. Its tree is `bd720c2266a395a30bd02d2b71760cd2d367fe7f`. The four requested modules ran in three direct unittest groups. All 298 live-map and CLI checks and all 160 hunk checks passed. The proof group ran 158 tests with zero failures, one PostgreSQL test skip and two packaging subtest skips. The packaging test passed on rerun with the installed Ruby and Rust tools. [The PostgreSQL check](GAPS.md) remains outstanding. On the separate nine-commit branch all 298 CLI and live-map tests passed again and the six file warnings disappeared.

These are private results. T-14730 still needs an actual landing and native verification by Claude after the current closes. The 20:14 UTC Sampo index held 3,712 open records after T-14730 was added. There were 168 unmerged local task branches. The 19:00 UTC paired windows remain the delivery baseline. No held production task started as part of this trial.

## December 20 at 20:14 UTC · Entry checks on the next landing

On `221cf36a6f` plus series-202, the complete live-map and command-line modules passed **298 tests in 93.462 seconds**. The separate cold-checkout reproduction dropped from two attempts to replace the unittest process to zero. All 65 parallel and handoff checks passed. A fresh native suite is running on `221cf36a6f` alone. Only its owner can report its release and close results. Keep the [integration steps](docs/FIX_PLAN.md) and [rollback notes](DECISIONS.md) with the changes.

Eight disposable clean worktrees accounted for 2,623 MiB. Another 244 MiB came from completed fixture directories in this cleanup. Existing Sampo builder lanes, outstanding returns and user files were left in place.

## December 20 at 20:10 UTC · Native check and lane trial

The native run `857f7d01d1671de5` on `22c6eaa244` ran 38,299 tests across 5,813 classes in 1,699.0 seconds. None were omitted. Only `test_live_map_coverage.LiveMap` failed. The retry reproduced the same missing preview field. A caller had supplied its own argument namespace. Claude landed `221cf36a6f`, reported 1,021 focused tests passing and started another full check. The original test remains. The six changes in series-202 still await review and integration after closes.

**T-14700, optional new lanes.** On a disposable Sampo checkout, excluding 17,764 mirrored paths reduced median checkout time by 61.9% and allocated space by 52.6%, or 167.7 MiB per measured checkout. The two layouts passed 81 tests each. Omitting the site failed. Early status calls were slower in the small checkout. The later read-only comparison favored it. [Measurements](docs/BASELINE.md) give both trials. [Decisions](DECISIONS.md) explains why the option stays off, how to test it and how to undo it. No existing lane changed.

The original live-map case and 71 other focused checks passed on a private copy combining `221cf36a6f`, series-202, the sparse option and the cold-cache fixture isolation. The active integration owner retains the release, closes and holds. [Outstanding checks](GAPS.md) supersede older notes about T-14706 and T-12527. The comparable before and after delivery counts below have not been increased by these test results.

## December 20 at 19:54 UTC · Current release and next six changes

Claude integrated patches 54–59 and 61, a doctest correction and a renewed Factory review record into `22c6eaa244`, tree `ff301582f43f5f7b28d395bcf852aee277f9447b`. The earlier run on `ffa15e90a8` checked 38,291 tests in 1,681.1 seconds. One of 5,813 classes failed and none were omitted. The failure persisted on retry. Its Factory review no longer matched the source. The integration owner reported 3,417 checks passing around the next landing. Its native verification is still running at this checkpoint. No additional task close is counted here.

**The private series** ends at `034fb77b50`. Use the six changes in `series-202` only after review and the current freeze. Original patch 60 was withdrawn. The [decision log](DECISIONS.md) maps the changes and their rollbacks.

* T-14668’s sixth reversal previously created an invalid `continue`. Three tests pass on the original code. Reversing all 13 selected pieces together produces valid code and three failed assertions. Group evidence is labelled. Other valid edits still need their own evidence.
* The verifier now distinguishes an earlier printed error from the terminal exception. The watchdog excludes the six rejected invocations it previously counted as workers. The delayed four-worker test passes, and suppressing a start is detected. The original remote case is unresolved.
* T-14705’s cold project lock fell from 1,445 to 25 ms on the repeat. Overall launch evaluation rose from 1.446 to 1.522 seconds. The [fixture and limits](docs/BASELINE.md) explain the difference. There is no measured improvement in autonomous task throughput.
* The first five changes passed 185 proof and 84 worker tests at `6a374a9354`. A file-handle warning prompted the final test-only cleanup. All 31 checks spanning the six changes passed without that warning. These groups overlap.
* All 17 older tasks still needed a close or an explanation at 19:47. The [member table](docs/LANE_REVIEW.md) identifies the remaining unchecked criterion and an existing test that detects the missing import. At 19:45 the Sampo index had 3,711 open records. The most recent comparable delivery windows are below at 19:00 UTC.

[Next milestones](docs/ROADMAP.md) are release and close verification, one supervised builder with a reviewed train, and a measured unattended day. Keep dispatch paused until released. The latest release and rollback instructions supersede older notes.

## December 20 at 19:23 UTC · Independent evidence for T-14668

A seventh private change, `64015dd7d7`, prevents the verifier from awarding credit for Python syntax errors it creates. The new fixture went from 2 of 3 changes credited by import alone to zero. It still credits the one tested value when an assertion checks it. A genuine syntax repair still passes. All 157 hunk tests passed in 112.728 seconds. The guard found one invalid edit in 203 prior reversals. T-14668 row 6 remains unproven by that method.

I checked the original behavior in isolated Git snapshots with each change's own tests. Three of four filing checks failed by assertion on `4f0f810905` and all four passed on `5881976ed6`. Both owner checks failed on the parent of `b25091afbf` and passed on that commit. All six passed on `ffa15e90a8`. This evidence covers the old filing and assignment behavior separately from any native close. See the scripts in `series-195` and [the decision and rollback](DECISIONS.md).

## December 20 at 19:17 UTC · Six follow-up changes ready for review

The primary checkout is on `ffa15e90a8` under a native check. I sent the integration owner a six-commit candidate on that exact base. It rejects an invalid regression proof, isolates a test server, prevents accidental dispatch or settings changes from preview flags, distinguishes a preview from a worker, checks time and spend under lock before serial launch, and fixes a command reload that could start a second server. The bundle and checks are in `series-194`. [Decisions](DECISIONS.md) lists each change and rollback. None of the six is included in the delivery counts below.

* On `9270d207c7`, 122 launch and worker tests passed in 55.922 seconds. Another 67 proof and command-server tests passed in 28.903 seconds, with fixture file warnings. The failing reload formerly left the launch group at 121 of 122.
* The mixed group improved from 199 of 200 to 200 of 200 on the first four changes at `a6bf4db9ce`. These groups overlap other runs. Do not add them to the native suite count.
* The 20 deliveries meet the recorded rule. T-14729 showed how a missing name in an older support file could be credited as a regression. T-14719, T-14721 and T-14722 have this exception in retained logs. Require separate behavioral evidence. The integration owner reported independent testing. Only T-14722 was among the five recent closes. None of these recovery results measures an autonomous workday.

## December 20 at 19:00 UTC · Twenty verified deliveries under supervision

**Twenty of 28 closes met the delivery rule.** The previous day had three of six. Five of the nine recent native close attempts on `28bd52f5f9` finished. Four were strong (T-14722, 14724, 14726 and 14727). T-14728 was marked `ok` and is excluded from the verified total. The [baseline](docs/BASELINE.md) gives the cutoff, exact denominators, capacity calculation and sources.

| Adjacent 24-hour windows ending at 19:00 UTC | Dec 19 | Dec 20 |
|---|---:|---:|
| Verified deliveries / distinct closes | 3 / 6 | 20 / 28 |
| Timed tool steps p50 / p95 | 35 ms / 1.242 s | 51 ms / 35.462 s |
| Tokens per completed task | Unknown | Unknown |
| Timed tool errors | 8 / 2,045 (0.391%) | 23 / 1,883 (1.221%) |
| Retries per launch | Undefined, zero starts | Undefined, zero starts |
| Stalled IDs recorded | 0 | 0 |
| Median whole-suite time | 3,483.5 s | 1,654.6 s |

Median suite time fell 52.5% across different revisions and loads. Timed steps got slower and more error-prone. Ten refused finishes cost 807 seconds. A held scheduler provides no estimate of unattended throughput, cost per autonomous result or model quality. Reaching 500 verified deliveries a day would require another 480 over this supervised total.

### What landed and what still needs native verification

* **Trunk.** Claude integrated the previously reviewed worker, cache, proof and test changes. Run `b6f1c43af695611b` on `28bd52f5f9` passed 38,271 checks in 1,808.3 seconds. A suite pass left four failed closes to investigate. See `close/out/` and [release gaps](GAPS.md).
* **Integrated at 19:03 UTC on `ffa15e90a8`.** Claude landed 18 changes plus three adjustments for the slot wait, Atlas import test and changelog. He reported 3,589 focused checks passed on that tree. The full suite and native closes are separate. Use the manifests in `series-{176,184,188}/`. The first candidate reduced selected reversals across 16 tasks from 318 to 203 (36.2%). All were attempted. One was syntactically invalid. The next changes bound the slot test wait, catch a duplicate state read and give usable first-install instructions. All 129 Factory checks passed. Tests detected 32 of 32 Factory reversals. The final supplement handles the proof checker's own docstring search and adds three regression cases.
* **T-9589 and T-14721.** The complete replay on `4ceadb7b2e` identified six unrelated changes and two documentation-only changes out of 34. All 26 remaining reversals were detected. Eleven failed by isolated assertion, 14 raised runtime errors, and one needed a larger block to remain valid Python. A runtime error proves that reversal disrupted the exercised path. It can break neighboring behavior too. See `series-188/OWNERS.tsv` for the exact range, attributed commits, test, outcome and log. These are diagnostic results. Neither task received completion credit from this replay.
* **T-14719.** Its three executable support files are filtered as tests. An independent check reversed each file's changes on both trunk and `87f9639b5f`. All six reversals failed their respective checks. Its contract also requires a successful T-9589 close.

Rollback instructions by change are in [decisions](DECISIONS.md). For a landed change identify the matching commit on the destination and revert it on a branch. Recheck the affected tests and native suite before integrating the rollback. No shared history or task records need to be rewritten.

### Next three milestones

1. Finish the native check on `ffa15e90a8` and retry the four held closes with independent proof. Then verify the follow-up proof and dispatch changes on their own combined revision.
2. Reconcile the 168 unmerged branches against 3,711 open records and fresh reviews. Start a verified batch with no stale acceptance and measure distinct verified deliveries per passing suite. A clean application alone admits none of the 84 clean candidates.
3. After release and restart conditions are met, run a bounded unattended day with per-launch cost and error tracking. Compare assisted and direct local models on the same held-out tasks before increasing concurrency.

## December 20 at 17:50 UTC · What is ready for integration

**The corrected four-module run passed 510 of 510 tests in 303.724 seconds.** The integration owner has the reviewed handoff files. This result covers private commits `5687be2bac`, `ae409bce3d` and `4daf141c2c` plus the two-slot SIGTERM fixture. The primary remained at `89d17cc157` during the measurements. No queue entry was closed by these experiments.

| Adjacent 24-hour windows ending at 16:55 UTC | Dec 19 | Dec 20 |
|---|---:|---:|
| Verified deliveries / unique closes | 3 / 6 | 16 / 23 |
| Timed step p50 / p95 | 34 ms / 3.199 s | 45 ms / 14.726 s |
| Recorded tokens per verified delivery | Unknown | Unknown |
| Timed step errors | 0 / 846 | 30 / 2,760 |
| Retry rate per launch | Undefined, zero starts | Undefined, zero starts |
| Observed stalled tasks | 0 | 0 |

This was supervised recovery. No estimate of autonomous capacity or model quality follows from it. The inventory at the cutoff had 3,714 open records including 879 inbox items. The 168 unmerged task branches overlap those records. See [the measured windows and experiments](docs/BASELINE.md).

### What changed since the prior report

* The worker now uses explicit private cache keys that pass the existing environment guard. Patch 20 keeps neighboring lines when possible. If that would break Python syntax it tries the full insertion, records the shared location and checks syntax again. Patch 21 requires matching sync ownership. Use `series-165` for 19–21 and 32. The earlier 19–21 stack is superseded.
* Eight individual test changes in `queue-164` cover the T-14720 assignments. Their successive focused runs passed 56, 43, 4, 92 and 9 checks. No waiver, acceptance or completion was recorded. Restoring a dead constant or an equivalent literal still yields the same behavior.
* Two further candidates in `history-170` correct the proof range at focus and the saved lane's integration point. On the fixed tree they reduce the T-6710 and T-6673 reversal list from 2,721 to 34. Tests noticed all four for T-6710 and 17 of 30 for T-6673. Three reversals required the neighboring lines as well. The reduction measures the size of the list. It does not establish the wall time of a successful close.
* All timing limits remained in force. A separate optimization to the Python parser had an inconsistent effect and is excluded. The private fixtures released 769 MiB. Logs, patch bundles and routing decisions were retained.

### Next three milestones

1. Integrate the worker and proof changes with the fresh review fixes. Run the native checks on that exact commit, invalidate stale worker results and compare local and worker execution before new dispatch.
2. Resolve the outstanding T-14720 proofs and ledger entries individually. Link current evidence to the remaining task branches, then admit only reviewed tips with matching criteria in a batch. A failed batch must identify its member before a new attempt.
3. Run a controlled, instrumented unattended trial after the restart hold is lifted. Include one complete day, comparable task cohorts, cost per verified result and escalation counts. Stop on false completion, a third identical failure or sustained pressure. The target of 500 per day needs 20.83 verified results per hour.

See [decisions and rollback by patch](DECISIONS.md) and [outstanding checks](GAPS.md). Evidence paths are relative to the private records folder. Older entries below are retained as history.

## December 20 at 17:00 UTC · Current recovery status

**16 verified deliveries in the latest 24 hours, up from 3.** Neither interval had an autonomous launch. Seven of 23 latest closes lacked strong evidence. Median timed steps rose from 34 to 45 ms and p95 rose from 3.199 to 14.726 seconds. The [baseline](docs/BASELINE.md) gives costs, coverage, denominators and the capacity estimate. No token savings or autonomous throughput improvement can be claimed.

Claude integrated the two routing changes as a55db9dade and 5f8cc62d6c, and reported all seven gates green on 7139daa5ff. The cache policy and terminal isolation also changed. By the measurement snapshot the primary had advanced 40 commits beyond 7139daa5ff to 88d062a8c9. Earlier passes do not establish release readiness on a newer candidate.

**Four private changes** applied together on 88d062a8c9 as 98d79f82ef, dbc7c37740, 739aa22e49 and 86b56ad7f4. On that combined tree, 324 direct tests passed in 76.336 seconds. See `records/dec20-together` and [decisions and rollback](DECISIONS.md). These are separate from the native suite and behind checks.

| Work | Evidence and remaining risk |
|---|---|
| Inbox review, 18 | In 5.863 seconds, 166 of 879 IDs matched comments across 113 committed files. 54 IDs point to 89 distinct methods. The cap omitted 26 locations on T-14400 and five on T-4403. One method can support multiple IDs or only part of a request. No automatic execution or credit. |
| Worker equivalence, 19 · T-14723 | With the same timestamp and file size, local read 2 and the worker read stale 1 under both bytecode settings. After repair both read 2. 22 checks passed, including the original TaskLifecycle case and simulated transports. Real worker costs and behavior remain unmeasured. |
| Mixed changes, 20 · T-14725 | Two wrongly proven changes now fail to earn proof. A comment beside another task's code no longer requires a code check. Five regression tests and 139 module tests passed after correcting the initial regression. |
| Conflict attribution, 21 · T-9589 | The real T-9589 history yielded 867 changes in cli.py. Using its six edit times and ten landings reduced the selected set from seven to five after this fix. Only lines 10600 and 10602–3 left the set. The five retained patch hashes match. The first excluded reversal consumed 432.3 wall and 664.64 CPU seconds in 01797785371830559423-1873294.json. The 13-line replacement in _focus_edit stays whole. |

The 3,714 open Sampo records include 879 visible inbox items. The 168 unmerged task branches have 66 missing returns, 44 changes requested, 26 outside the open index, 17 unbound, ten stale returns, one acceptance mismatch and four returned. These categories overlap the queue. No automatic merge follows from a return.

The next three milestones are a verified release of the four repairs, verified closes for T-9589 and the eligible T-14720 cohort, and an unattended 24-hour cost and quality trial once restart is authorized. [Remaining checks](GAPS.md) spells out what still prevents sign-off.

## December 19 at 19:09 UTC · First 13 integrated, verification pending

The primary advanced from 3421f91db2 to 11005a1c90. All 20 files from patches 01–13 matched the tested snapshot. The integration commits, in table order below, are `be0469f28e 898c56e3ff eaf785f210 282caf3805 be569e9b4b e9e502455a 689cd31c35 5f3d067b47 4956cf0e60 31e3764d26 019608c4a0 d643cd1304 11005a1c90`. Use the corresponding commit for each [rollback](DECISIONS.md). None of these edits establishes a verified closure by itself.

The earlier full run bb8d3343badc22f9 on 3421f91db2 failed three classes. Cold routing used 32.0 CPU seconds and 34.889 elapsed against two 30-second limits. It passed alone. HotPathImports and ModelProbe failed again. The fallback on 9d41eb6a9a also failed, then the hook benchmark failed and the attempted revert conflicted. T-7318 remains verifying, with T-14693 tracking the conflict. The controller stopped at 18:51:24 after 3,789 seconds. Its 92-second comparison was derived from short runs. These are pre-integration failures.

| Additional private repair | Before | After | Evidence under offline-128/records |
|---|---|---|---|
| 15 · 43d1641cb9 · test routing | Mean cold CPU 22.584 s | 13.652 s, down 39.5%. Zero changed routes. | route-red, route-wide (25 passed), route-before and route-after pairs |
| 16 · 72f3eaf754 · helper changes | Two importers missed a new browser and Cargo dependency | Correct on creation, deletion and re-addition | routes-stale-red, routes-stale-wide (26 passed including the original speed limit) |

[Baseline](docs/BASELINE.md) separates import measurements from hook timings. [Gaps](GAPS.md) lists the remaining native checks. The next three milestones are a green integrated candidate, a delivered multi-member train with independently reusable proof, and a controlled day of autonomous deliveries after the hold is lifted. No new delivery rate or model quality result is available.

## December 19 at 18:21 UTC · Thirteen isolated changes ready for integration

The most important fixes make runners compete for the same CPU slots and let a fresh strict merge train preserve evidence for later linked checks. **No new verified delivery is credited here.** Claude owns the native run on 3421f91db2 and integration. These are 13 independently tested commits on the same base in the private Sampo checkout `~/.cache/claude-ops/coord/offline-128/src`. Patches, test records and the final file hashes are one directory above it. They have not been published to the primary checkout.

| Patch and source | Observed result | Focused checks in records/ |
|---|---|---|
| 01 CPU slots · a23135a7ac | Two processes took the same numbered slot. Now the second can take it only after release. | slot-pair-red, slot-wide 101 passed |
| 02 train · 0230cb42e4 | Missing module proof became valid for both original members after delivery. Changed receipts or undelivered members prevent reuse. | train-red, train-evidence 207, train-mixed 93 passed |
| 03 T-10826 · b37bda89c3 | With unreadable private terms, no report or enrollment. After recovery, exactly one of each. Selected test port from a27d45bcee. | factory 54 passed |
| 04 T-14309 · fe138f26ee | An explicit 900-second check had 300 seconds for the control. The fixture now has up to 900 each for control and reversal. | ablate-red, ablate-wide 101 passed |
| 05 T-12616 · 589f65b167 | A silent loss during sync names the missing file in both result and warning. | sync-wide 41 passed |
| 06 sync cost · bd2fe38415 | With 24 lane edits and one loss, 98 Git calls fell to at most 7, at least 91 fewer calls. With no merge edits, at most 3. | sync-cost-red, sync-cost-final 42 passed |
| 07 T-11560 · 67fd43394c | Missing and adjacent failure excerpts no longer borrow an unrelated assertion. | cause-red, cause-wide 34 passed |
| 08 T-10805 · 56e8433bfd | The watch hint gives a bounded contributor example. Builder restrictions still apply. | watch-red, watch-wide 6 passed |
| 09 T-14455 · e2e9f7ac0a | Recognize a circular merge check on the selected lane by literal absolute path, including paths containing another task ID. | lint-red, lint-final 92 passed |
| 10 T-13390 · d598d9eedb | A close with a test class removed after intake fails despite a green suite. | missing-wide 25 passed |
| 11 T-14313 · 7e9fbee991 | Dependency cycles stay blocked under conflicting new and cached capacity advice. | cycle-wide 36 passed |
| 12 T-11954 · 96dfc5c0cd | Two ready tasks launched their stub builders exactly once each with review in lead mode. | lead-wide 28 passed |
| 13 T-13238 · f2a66efc86 | No braille cells in three stationary layouts, idle and busy. Replacing the ring's pixel calls with fine dots tripped the new test. | map-control, map-final 9 passed |

All 13 patches applied in order onto an isolated snapshot of the base. The same diff passed 53 targeted Python checks and nine UI tests. The UI fixture used Bun's test import in place of the host test import. The shipping sources were unchanged in that fixture. See `records/together`, `records/map-together` and `together.sha256`. Counts overlap. No timing result here measures a production speedup. [Decisions](DECISIONS.md) gives the individual reversals, including how to drain the old slot pool.

**Backlog.** The 17:23 inventory contained 3,703 open items, including 866 inbox captures. A comparison at 17:49 found 167 of 168 task tips conflicted using plain Git against 3421f91db2. The remaining tip T-14555 changes protected fixtures. Four conflict sets resolve with the changelog union rule alone, but still have return or review issues. See private inventory reports a2c-124 through a2c-127. These counts overlap the task ledger. Claude reported 34 review passes and 14 requests for changes at 17:54. No review result alone earns a close.

### What the last two days show

The last comparable windows ended at 13:05 UTC. The scheduler remained held. The reported deliveries include supervised work. No measurable improvement to the autonomous rate follows from the private changes.

| Sampo, adjacent 24 hours | Dec 18 | Dec 19 |
|---|---:|---:|
| Verified deliveries per day | 36 | 3 |
| Unique closes | 39 | 6 |
| Timed step p50 / p95 in ms | 28 / 2,059 | 30 / 2,058 |
| Recorded tokens per close | 4,806 | unknown |
| Recorded tokens per verified delivery | 5,207 | unknown |
| Timed tool error rate | 2 / 4,052 (0.049%) | 0 / 789 (0%) |
| Retry rate per launch | undefined, 0 / 0 | undefined, 0 / 0 |
| Stalled task IDs | 0 | 0 |

The token ratios divide the window’s recorded token count by closes or verified deliveries. Day two had no project spend rows. A zero stall count during a dispatch hold gives little information about recovery during normal work. [Baseline details](docs/BASELINE.md) include the script, boundaries, exclusions and sample coverage.

At the observed 3,447.4 seconds per uncached suite, one serial verifier has room for about 25.1 full suites a day at continuous use, before diagnostics. Supporting 500 deliveries per day at that speed would require 20 distinct verified deliveries per suite at full use, or 25 at 80% use, even before extra checks and retries. These are lower bounds for that workload. Track delivered tasks divided by full runs, the number of still-uncovered modules and actual repeat CPU seconds. Never satisfy the ratio by counting closures with missing checks.

The 453-file and 503-file selections for T-10858 and T-11758 overlapped by 449 paths when measured at 17:22 UTC. Their 2,189 common class names accounted for 8,440.95 CPU seconds in the earlier full run. Four re-export names could not be attributed by class ID. That historical CPU cost cannot predict avoided wall time. These selections expire on a new revision or brief change.

**Next three milestones.** Land the reviewed changes and run the complete release checks. Demonstrate two correctly proven deliveries with shared evidence and one supervised hour of clean dispatch. Then measure an uninterrupted 24-hour trial. [Roadmap](docs/ROADMAP.md) gives the release criteria. [Open checks](GAPS.md) includes the reproducible interpreter difference and the remaining work.

## December 19 at 17:22 UTC · Native suite and diagnostic results on 909833ee8c

**The local suite reported 38,100 tests with zero failed classes and a partial result.** It credited 1,339 verified modules. A skip or expected failure prevents a claim that every test passed. All six diagnostics succeeded. One external input changed during verification. The original controller exited 1 after the native success. A separate guarded run repeated all six diagnostics on the current inputs and exited 0. The original receipt and failure log remain intact. This report is on a separate branch so the build's verified Git identity is preserved.

| Native suite | 4799 | 4809 | 4819 |
|---|---:|---:|---:|
| Tests run | 38,087 | 38,097 | 38,100 |
| Failed classes of 5,800 | 16 | 1 | 0 |
| Suite seconds | 4,595.8 | 3,427.4 | 3,447.4 |
| Peak group memory, MiB | 3,985 | 3,800 | 3,869 |

The last suite took 1,148.4 fewer seconds than 4799 (25.0%) and 20 seconds more than 4809. These are three different revisions under variable host load. See [the baseline](docs/BASELINE.md) for the paired installer check and adjacent-day throughput, step latency, token, failure, retry and stall measurements. There is no measured autonomous delivery improvement while dispatch is held.

**What is still blocked.** Sampo has 3,703 open items, including 866 inbox items, and 168 unmerged task branches. There are 22 linked test obligations. At 17:22 UTC T-10858 and T-11758 each had four steps with evidence and a clean, merged task tip. Their current selections contain 453 and 503 files, sharing 449. Neither has a current gate or delivered batch covering that selection. Keep both open. A 507-file union would eliminate 449 repeated selections if Sampo can individually prove both results, including their UI and non-Python stages. It does not imply equal time savings.

**Next three milestones.** Verify those two tasks individually, demonstrate one supervised hour on a proven route, then measure a 24-hour unattended run. [The roadmap](docs/ROADMAP.md) gives the exit and stop conditions. [Decisions and rollback](DECISIONS.md) records the controller discrepancy and how to back out each change. [Gaps](GAPS.md) explains what the successful checks leave unresolved. No scheduler, model expansion, external publication or new task close followed this release.

## December 19 at 16:02 UTC · One release failure remains

Release 4809 on fc0936854a cleared all 16 previous failures. One other test timed out waiting for the Sampo parent to stop. The result is red. The controller stopped before the six diagnostics. Worker dispatch remains paused.

| Uncached suite | 4799 | 4809 |
|---|---:|---:|
| Executed / omitted | 38,087 / 0 | 38,097 / 0 |
| Failed classes / total | 16 / 5,800 | 1 / 5,800 |
| Suite seconds | 4,595.8 | 3,427.4 |
| Peak group memory, MiB | 3,985 | 3,800 |

This run took 1,168.4 fewer seconds (25.4%). The workloads differ by ten tests and system load varies. This is a release comparison. The paired installer benchmark and adjacent-day delivery metrics below answer different questions.

The repair in 7cd48437a7 covers process cleanup during startup and bounds the final wait. The test in be24c350dd records stacks before its original deadline. Runs 4815 and 4816 passed 118 and 18 checks with overlapping coverage. The evidence and [rollback steps](DECISIONS.md) distinguish the two reproduced bugs from the unresolved origin of the intermittent timeout. No task was marked done by these runs.

## December 19 UTC · Release repair checkpoint

**Keep dispatch paused.** Run 4762 on 90b8b08ba7 passed 37,644 tests across 5,769 classes in 3,450.8 seconds and all six additional diagnostics (run a33d53a58e242ff4). The later integration changed 228 paths through abb6f08a94. Run 4771 stopped on memory pressure and supplied no verdict. The next complete run 4799 on d57ab36a66 failed 16 of 5,800 classes across 38,087 tests in 4,595.8 seconds, none omitted. Controller exit was 1, run ID 12d5c360dbb3faff. Peak group memory was 3,985 MiB and minimum available memory was 42,344 MiB. A test waited 1,280 seconds for a lock because it still simulated the old sleep call. Some waits overlap other tests. Saving that entire amount on the next release is not guaranteed.

The recovery branch at 8b1fe2660f combines three sets of repairs. It bounds the wait test, stops repeated observations from earning a fresh budget, clears repetition counts between tasks, resolves a page proof and lesson drafting deadlock, trims prompts and fixes outdated fixtures. Run 4808 passed all 194 tests from the 16 failed classes and the task-transition controls in 79.661 seconds with no skips. A fresh complete run is required on the final tree. No release or task credit follows from a partial rerun.

| Sampo only, 24 hours ending at 13:05 UTC | Dec 18 | Dec 19 |
|---|---:|---:|
| Verified deliveries / unique closes | 36 / 39 | 3 / 6 |
| Started / verified from those starts | 0 / 0 | 0 / 0 |
| Step p50 / p95, ms | 28 / 2,059 | 30 / 2,058 |
| Timed tool errors | 2 / 4,052 (0.049%) | 0 / 789 (0%) |
| Runner retries / launches | 0 / 0 | 0 / 0 |
| Stalled task IDs | 0 | 0 |
| Recorded tokens / close | 4,806 | unknown |
| Recorded tokens / verified delivery | 5,207 | unknown |

Both days had zero dispatch starts. A retry rate with no launches is undefined. The later three results came from linked evidence for earlier closes. Session-level attribution is incomplete. [The baseline](docs/BASELINE.md) gives the exact definitions, failure counts and limitations. [The local trials](docs/LOCAL_EVAL.md) yielded zero correct patches from two attempts. No frontier comparison, lower cost per delivery, unattended day, 500-per-day rate or causal improvement in daily throughput has been demonstrated.

**Measured gains.** A paired native run of the same 96 installer checks fell from 92.8 to 36.0 seconds (61.2% less wall time). Peak group memory fell from 3,151 to 510 MiB (83.8% less). The installer fixture now honors private state and avoids detached index builds. The 20-sample hook comparison below is separate. The private fixture cleanup reclaimed 382,484,480 allocated bytes. No evidence identifies a single cause of the desktop freeze.

**Remaining work.** The 13:33:42 UTC inventory has 3,703 open tasks including 866 inbox items, of which 860 lack criteria. The count of unmerged task branches fell from 169 to 168. T-8289 still needs review. Of 22 linked obligations, T-4881 has a done brief and an unresolved historical flag. The first two task-specific checks are T-10858 and T-11758. Neither has been closed on the strength of a release.

**Next three milestones.** After a clean integrated release, verify two individual tasks, supervise one independently proven worker for an hour, then measure a 24-hour unattended session. [The roadmap](docs/ROADMAP.md) sets stop conditions. [The decisions](DECISIONS.md) give per-commit rollback and the rejected changes. [Open gaps](GAPS.md) cover the verification, accounting and route prerequisites. No managed repository was used for testing.

## December 19 UTC · Release and receipt review at 10:43

The local integration branch advanced to 292bf68d3b after 541 tests across 79 jobs in 173.4 s. The last completed full run was red at the startup limit. The new release 4741 started at 10:33:29 with one pending merge, T-10858. The nine task selections had no skipped paths or changes in their required modules, tests or files versus 4645. These are inputs to verification. A fresh full run, independent diagnostics and per-task evidence still decide what shipped.

For 20 fresh projects per revision under the same CPU allocation and temporary storage, the median first launch fell from 129.95 to 110.75 ms, a reduction of 19.2 ms or 14.8%. Both groups stayed within 150 ms. On two CPUs and disk storage the repaired version still exceeded the limit on 5 of 20 launches. The separate 20-run benchmark reported 72.3/124.3 ms wall p50/p95. See [the timing samples and reversal steps](DECISIONS.md). These are startup measurements. The [last adjacent-day delivery comparison](docs/BASELINE.md) remains 37 versus 0 verified deliveries on days with no launches.

The private cache cleanup recovered 486,305,792 allocated bytes in 16 finished fixtures. No current evidence identifies the cause of the freeze. Keep real dispatch held while the release, affected checks and isolated model trial remain outstanding.

The private queue revision f0855dfb69 passed 5,020 tests. Four [later corrections](DECISIONS.md) cover impossible process IDs, merge failure attribution, deferred checks and interrupted closes. Their focused tests passed. Require a new combined result on the actual integration tree before using it.

## December 19 UTC · Queue candidate and six follow-up fixes

The private queue candidate b447839975 passed 4,666 tests. The separate branch ending at ca5cc31a6f adds corrections for task ownership during recovery, review tier after renames, preview exports, picture defaults, panel headings and repeated history reads. The seven related export, privacy and cache modules passed 779 tests together in 173.121 s without skips. See [rollback details](DECISIONS.md) and [the historical task review](docs/LANE_REVIEW.md).

For one 17-position verification history replay, Git calls fell from 117 to 39 and elapsed time from 25.711 to 8.596 seconds. All eight missing positions remained visible. [Measurement limits](docs/BASELINE.md) matter here. None of these checks alone proves a task delivered, a sustained speedup or a stronger model. The last adjacent day comparison below remains the delivery baseline. Reconcile the current primary release and isolated model trial before publishing. The next three [milestones](docs/ROADMAP.md) cover integration, a supervised hour and an unattended day.

## December 19 UTC · What the hold and release checks cost

In the [two days ending at 09:10](docs/BASELINE.md#december-19-utc--adjacent-days-ending-at-0910), verified deliveries fell from 37 to 0. All 37 belonged to earlier launches or manual work. Six newer closes split into two weak and four awaiting linked checks. Step p50 rose from 28 to 30 ms and p95 fell from 2,118 to 1,405 ms on a different mix of work. Errors were 2/4,001 and 0/771. Stalls were zero on both days. With 0 launches on both days, retries per launch are undefined. The earlier day recorded 4,686 tokens per close. The second day has no usage rows. No evidence supports autonomous throughput, model quality or cost improvement during this hold.

Of 169 unmerged task branches, 66 lacked a return, 45 had changes requested, 26 were outside the index, 17 lacked a binding, ten had stale returns, one differed from its acceptance contract and four were returned. A return still requires review. The additional repairs to the release tests leave every branch and owner check intact. See [the seven attempts](docs/BASELINE.md#december-19-utc--cost-of-seven-failed-releases) and [per-change rollbacks](DECISIONS.md).

The next three milestones are a strict release with task-specific proof and linked checks, a single supervised Sampo worker for one hour after the isolated model passes, then a measured unattended day. Preserve the operator holds and local-model disable. Widen only after observing better verified yield with adequate host memory and zero false closes. The target of 500 deliveries per day requires one verified result every 172.8 seconds across the pipeline.

## December 19 UTC · 08:27 handover and queue checks

The release attempt at f546b95ff1 stopped on two timing-sensitive tests. [The decision log](DECISIONS.md) records the failing controls, the three test changes and the reversal order. The repaired primary at 23b98f66d3 entered uncached verification at 07:59:57. Its result remains pending at this checkpoint.

Combined run 4643 on the private 2a618bcff6 passed 4,422 tests in 1,283.327 seconds. The two subsequent changes address false duplicate labels and an early retry after a runner restart. The former corrected eight planted examples. The latter prevented an eligible retry after just one minute in the new process. [The measurements](docs/BASELINE.md) come from isolated checks. No delivery or cost gain is inferred. Private cache cleanup recovered 1.84 GiB.

Next verify the paired changes together, reconcile primary results and run the isolated trial. The next three operational milestones remain the private model trial, supervised integration and an unattended day as described in [the roadmap](docs/ROADMAP.md).

## December 19 UTC · 07:39 candidate results

[The combined check](docs/BASELINE.md) passed 4,310 tests on f4d0b69c23. Two historical returns still lack the individual approval and merge evidence required by Sampo despite all 582 targeted tests passing. A separate timing check met its five-minute limit with 48.1 seconds to spare. These are overlapping checks, with no live completion credit.

The independent review identified inconsistent spend records after a diagnostic. [The accounting change and rollback](DECISIONS.md) cover two failing controls, 94 passing cost checks and 36 passing task checks on 28feeef8c6. Its integrated verification remains due. See [lane history and remaining conditions](docs/LANE_REVIEW.md).

## December 19 UTC · 06:53 release checkpoint

The 4441 release at 18ffd0da58 passed the 37,628-test uncached suite, doctor and roundtrip. SessionStart p95 missed the 150 ms budget by 2.9 ms. The release stopped. Interactive sessions were staging an extra durable update. On the same isolated workload with 40 launches, c9e58fca31 reduced median startup by 14.4 ms (15.0%) and p95 by 12.9 ms (11.6%). See [the measurements and rollback](DECISIONS.md). The revised f546b95ff1 entered native verification at 06:51:47. No verification credit or dispatch follows from a focused benchmark.

The combined check at 3a8b782e44 had seven failures and one error in 4,185 tests. 4d3374cb7b cut the peak processes and threads of six train fixtures from 50 to 14 (72%). The rerun took 24.2 seconds, down from 27.4 in one isolated comparison. The observed time difference includes run-to-run variation and different task limits. [Lane review](docs/LANE_REVIEW.md) describes why the backlog still needs individual evidence. The repair batch, live task dispositions, private worker trial and sustained throughput remain unverified. See [the last complete day](docs/BASELINE.md) for the actual delivery rate.

## December 19 UTC · No verified delivery in the latest measured day

In the [two days ending at 04:37 UTC](docs/BASELINE.md), verified tasks fell from 37 of 40 closes to zero of six. Four still required linked checks and two had weak evidence. No worker launched in either interval. The supervised fixes do not establish a speed or cost improvement in autonomous operation.

| Measure | Earlier 24 hours | Later 24 hours |
|---|---:|---:|
| Verified deliveries | 37 | 0 |
| Recorded step p50 / p95 in ms | 32 / 1,049 | 24 / 4,680 |
| Tokens per close | 646,283 | 23,269 |
| Step errors | 2 / 2,811 | 0 / 1,980 |
| Readmissions / launches | 0 / 0 | 0 / 0 |
| Observed stalls | 0 | 0 |

Both retry rates are undefined. Median recorded latency fell 25% while p95 rose 346%. The non-running scheduler makes either change a poor predictor of future worker throughput. The [decision record](DECISIONS.md) separates the protected release, the interrupted combined check and the new private resolution.

## December 19 UTC · Combined private candidate

Check 4528 includes all twelve queue changes below and 31 additional changed methods. The release on 18ffd0da58 and the combined candidate each still need their own verdict. The current inventory contains 3,703 open tasks, including 866 inbox items. Of 452 unmerged refs, 169 are task refs. The 935 checkout records, one outstanding post-merge check and 25 linked obligations overlap these counts. No additional completion has been credited.

## December 19 UTC · 04:34 queue branch

The primary release at 18ffd0da58 was still waiting for the desktop reservation. No general service has been restarted. Neither 3a93121b49 nor its follow-up at 0aeceb3d5e is a released revision. The follow-up contains twelve separately tested changes. [Rollback and measurements](DECISIONS.md) and the [task review](docs/LANE_REVIEW.md) distinguish local verification from original delivery.

| Isolated observation | Before | After |
|---|---|---|
| New serial and pool pressure cases | 4 failed | 4 passed, six with adjacent controls |
| Late serial launch | Attempted a child under pressure | No child, two checks in the configured fixture limit, no remaining claim |
| Hourly coordination | 4 new cases failed | All passed, including a fifth case with a failed status write |
| Registered builder with a two-module fixture | The unnamed path normally takes the whole suite | One module selected. Explicit full and verifier runs both detected the failing second module |
| Python selection with an extra UI obligation | The first draft stopped before testing | One Python test set ran and the UI test remained due |

The real task behind the builder report described about 50 minutes of repeated work. The fixture measures selection and correctness. There is no measured production saving from this branch. For a production comparison, retain full post-merge receipts, count actual worker CPU seconds per distinct delivery and compare launch cohorts after the isolated trial. Audit the Python, UI and fresh train requirements again after any integration change.

## December 19 UTC · 04:06 candidate update

The combined check now covers 393 changed test methods compared with 18ffd0da58. Two visual checks have separate evidence from run 4288 at the unchanged live-page source. [Targeted results](docs/LANE_REVIEW.md) include the corrected file handles and a duplicate billing check. These tests add no production throughput. The primary release was still waiting for the desktop reservation at this snapshot. Keep the scheduler paused.

## December 19 UTC · 03:52 delivery count

**One verified delivery in the last 24 hours.** Of seven closes, four still owed linked checks and two had weak proof. The previous window had 36 verified deliveries among 41 closes. Neither window had a verified delivery attributable to a new launch. See [the measured windows](docs/BASELINE.md) for denominators, spend and missing usage.

| Measure | Earlier day | Later day |
|---|---:|---:|
| Verified deliveries | 36 | 1 |
| Step p50 / p95 in ms | 47 / 2,385 | 24 / 2,196 |
| Tokens per close | 1,236,632 | 23,741 |
| Recorded step error rate | 0.122% | 0.031% |
| Readmissions per launch | 1 / 2 | Undefined, no launches |
| Recorded stalled tasks | 0 | 0 |

The latest inventory rehearsal found 3,703 open tasks including 866 inbox items. Of those inbox items, 860 lack criteria. The 169 unmerged task refs overlap this backlog. A single immediate acceptance run for every item would be impossible with 1,991 open briefs missing a runnable check. The 500/day objective requires one independent verified result every 172.8 seconds across the system. Neither the current queue nor the paused worker provides evidence for a completion date.

The combined candidate check must cover 391 new or changed test methods relative to 18ffd0da58, including two opt-in visual checks already run separately at the same live-page source. The broader suite and a release receipt for this candidate are still due. The next three milestones and rollback notes follow below.

## December 19 UTC · Results at 03:51

The two independent readers supplied 17 proposals covering ten Sampo tasks and one related capture. All 17 have focused checks on repair/batch-witness-1218 through 74a7229e3f. The eight-lane grouping fixture used two Git calls instead of 24, a 91.7% reduction. Parallel requests shared one tree read instead of two. One documentation check used one parser read instead of three. A concurrent fix and a concurrent request were both lost to the old scheduling memo in the fixture, and both were picked up after the repair. [Review, measurements and rollback](DECISIONS.md) include the limitations.

Primary integration remains 18ffd0da58. The private train is 139 commits ahead before this documentation update. Its focused results do not establish 139 verified tasks. Full release 4441 was waiting on the foreground reservation. The original partial lanes, verification holds and 500/day target remain open.

## December 19 UTC · Recovery after the desktop interruption

The last full release failed one of 37,626 tests. Two direct repairs landed on foreman/build through 18ffd0da58. Test workers in the lane drill retain their parent's CPU allocation and report where a launch stopped. All five recovery cases passed under a one-slot limit. All 33 focused checks passed on the published revision. One failure in the earlier full run remains unproven until a new complete release including its six diagnostics. The guarded successor was held at 03:39 UTC by a foreground application.

The separate recovery branch through 67dd848bb5 passed 377 Factory checks in 67.9 s. An oversized event stream reconnected for the full 30-second failing case before the change. It now stops after three refusals at the same cursor. The synthetic review fixture caught both missing programs instead of one and accepted all three controls. Neither trial measures production model quality. See [measurements](docs/BASELINE.md), [rollback by commit](DECISIONS.md) and [remaining independent approvals](GAPS.md).

The adjacent 24-hour windows through December 18 at 21:58 UTC recorded 39 and 3 verified closes. Recorded step p50/p95 went from 71/53,355 ms to 29/1,741 ms. Tokens per close were 4,696,151 and 20,540. Step errors were 47/2,291 and 2/4,250. Repeat launches were 6/24 and 0/0, with zero observed stalls in each window. The second window had no launches. This cannot establish an autonomous speedup or support 500 verified tasks a day.

The next three milestones are the isolated supervised worker trial, one supervised hour of independent Sampo deliveries, then a full unattended day. Require a valid native receipt first. Count one verified outcome per task and retain every hold on missing evidence.

## December 19 UTC · Targeted validation and recovery

A filtered native test took 20.8 seconds at the median, down from 32.3 seconds under the same CPU limit. The runner now avoids loading unrelated modules for that request. Duplicate acceptance launches and a second model call on an empty close both reproduced in fixtures. Each now launches once. Three pilot recovery fixes protect live checkouts and preserve uncertain evidence. Bisect now bounds actual probes even after skips. See the [measurement](docs/BASELINE.md) and [rollback table](DECISIONS.md). These branch results contribute zero verified task closes.

## December 19 UTC · Supervised recovery on the separate train

The native 4304 verifier started at 01:08:16 UTC on e8f6cb8a1d. Its predecessor failed three tests. The full rerun requires all six follow-up checks. The local trial has a new export of that revision and an independent fixed grader. The negative control failed five of eight tests. The known solution passed all eight. Neither control is a model result. Keep the main checkout fixed until the native checks and release follow-up are resolved.

On the separate branch I reproduced a destructive recovery of a staged revert and the loss of a checkout during resume. After the change, all 23 related checks passed. The training filter passed 68 checks and recall passed 69. The review cache passed groups of 56, 59 and 35 including conflicting verdicts and equal-clock eviction. The flaky-test reporter passed 29. Settings safety and reference checks passed groups of 34, 31, 8, 124 and 266. Guard cost reporting passed 58. The test digest passed 48 with pytest installed privately, including the ambiguous multi-run failure. The merge documentation gate passed 99 including the hidden-edit reproduction. Groups overlap. A passing group counts as no task delivery.

The [decision log](DECISIONS.md) records each change and how to undo it. The [baseline](docs/BASELINE.md) describes what historical data can and cannot prove. The [lane audit](docs/LANE_REVIEW.md) separates an integrated alternative from the original task and records unresolved operations. The next three milestones remain a graded local trial after release, supervised delivery of reviewed items, and a 24-hour run with verified delivery, accuracy, retry, latency and cost measurements. A later integration tip needs its own release receipt.

## December 19 UTC · Release 4204

Release 4204 at 1ff3ab19e6 took 61m59s end to end. Two classes failed, down from eight in 4046. All six follow-up checks remain outstanding. T-10858 stays pending and this run earned zero verified deliveries. A previous attempt, 4148, stopped on memory pressure during a separate throttled test. No such stop occurred in 4204.

WatchKind matched four of five events. A FIX expected on its own tick appeared alongside a later FEATURE. With the verifier pool deliberately full, the old origin lookup reproduced an empty poll followed by both items. The corrected lookup returned one item per poll. The 34 related checks passed. All 16 Foresight cases also passed with the mocked CI paths enabled inside a private network namespace.

Both browser p95 values fell from 66.7 ms in the failing suite to 16.7 and 16.8 ms in the guarded focused run. This comparison covers different workloads. The full rerun must confirm it. The [baseline](docs/BASELINE.md#december-19-utc--release-4204) separates the isolation and affinity trials. [Decisions](DECISIONS.md#december-19-utc--release-4204-blockers) lists individual rollbacks. No speedup in autonomous delivery has been measured.

## December 19 UTC · Independent integration checks

The separate batch reached 7dc40cde76 with 73 commits since the protected candidate, including reversals. [Connector checks and rollback](DECISIONS.md) cover the outbox and seven new service kinds. The fixtures did not call a real destination. A draft receives no delivery credit. An HTTP success carrying an explicit write refusal also gets none. The proposed first-owner limit was removed because its package review expired. The original Factory source passes all 157 selected checks after the reversal. See the [review procedure](GAPS.md). These are branch tests only. The original task branches, native proofs and live service behavior are separate questions.

## December 19 UTC · After the pressure stop

The protected candidate remains 1ff3ab19e6. The later independent batch has 66 commits through 4ec7124f74, including records and a reversal. The release guard stopped 4148 on pressure from a separate memory throttle. The corrected inventory scanner consumed at least 80.6% less sampled peak memory on an expanded test selection. The planning fixture used 183 Git subprocesses, down from 199. See the [baseline](docs/BASELINE.md) for denominators, resource limits and repeatability. A deferred completion stalled in a standalone test. I reverted it, preserved delivery when no consumer exists and verified the corrected handoff on 201 checks. [Decisions](DECISIONS.md) details individual changes and rollback.

The private [branch review](docs/LANE_REVIEW.md) found 127 cases where a branch still at its base concealed a different review tree. None counts as a branch merge. The builders remain held. Use the preceding matched windows for live throughput. The 500/day target, sustained model quality and cost savings remain unproven.

The lookup experiment on 719 sampled classes used 69.6% less CPU on all hits and 22.7% less on all misses with joins. An idle page server shut down in a median of 35 ms versus 487 ms. Neither estimate is an end-to-end result. All 468 historical trains lack adequate paired test-selection data for a measured escape rate. New train records allow joining actual selections and delayed failures by exact merge. No gate has been removed.

## December 18 UTC · 23:50 checkpoint

Integration is pinned at 1ff3ab19e6 for the uncached release. Repair branch 41453c7e50 has 46 additional commits including records and reversals. See [decisions](DECISIONS.md) for causes, tests and per-change rollback. The branch now protects delayed builder returns and active leases, routes repeated rework away from a fourth identical attempt and isolates model comparisons. The [selection experiment](docs/BASELINE.md) reduced CPU time 31.7–36.3% on two large changes with the same selection digest. This excludes the cost of running tests. A private pack saved 689.72 MiB net. No live worker, paid trial or task credit from these checks.

| Sampo flow, adjacent 24 h ending 21:58 UTC | Dec 17 | Dec 18 |
|---|---:|---:|
| Verified deliveries / closes | 39 / 48 | 3 / 9 |
| Step p50 / p95 in ms | 71 / 53,355 | 29 / 1,741 |
| Logged tokens per close | 4,696,151 | 20,540 |
| Step errors | 47 / 2,291 | 2 / 4,250 |
| Repeated launches | 6 / 24 | 0 / 0, undefined |
| Observed stalls | 0 | 0 |

The later window has no fresh starts. The apparent latency and cost drops cannot establish any change in autonomous delivery. At 65 minutes per release, ten to fifteen successful deliveries per run imply about 221 to 332 per day even without idle time. A sustained 500 needs at least 23 verified results per release at that cadence or a shorter critical path.

The next three [milestones](docs/ROADMAP.md) are the exact release with six checks, one independently graded local trial and a verified integration batch. Thereafter measure supervised and unattended operation. [Lane review](docs/LANE_REVIEW.md) separates existing changes from branches and open criteria.

## December 18 UTC · Release 4046

The full check of 542f0709f4 returned red at 23:06:42 UTC. All 5,768 classes ran. Eight failed and the six subsequent checks for T-10858 did not run. The verification record stays pending. No builder ran or earned a delivery from this test. The [decision log](DECISIONS.md) lists six corrections and separate rollback paths.

The private shutdown reproduction joined head 7fb85a810 behind 99fdd5b6e, then left a marker that could turn a recorded termination (143) into an apparent kill (137). The new case verifies the exit, waiting request, grant and absence of another push. All 77 shipping checks passed. At delays of 1.06 and 2.08 seconds, the hook emitted timing text and then a separate slow event. Both delays now pass in the private fixture. The real hook and production deadlines stay unchanged. The startup rule went from 5,794 to 5,692 bytes under the existing 5,700 limit. The command inventories now cover 261 commands.

Next gates are a fresh uncached release with the six diagnostics, one isolated local worker with independent grading, then a supervised scale check before any unattended run. The results below cannot establish a sustained rate for the repaired tree.

## December 18 UTC · 22:51 pre-release checks

The release remains on 542f0709f4. A separate branch carries the changes in [the decision log](DECISIONS.md), with one rollback path per change. These include serial crash protection, project holds, bounded worker cleanup, isolated local comparison builds, model identity and restart fixes and grading corrections. All six patches from the latest parallel inbox pass passed targeted review and tests. No inbox closure or autonomous speedup is inferred.

The read-only batch scan found 227 host records including ten without a current open member. Across 1,302 task IDs, 1,266 of 2,864 acceptance rows resolved to tests. Of 1,207 unsupported rows, 904 lack a command. A further 391 rows did not resolve, including 353 using filters. The strict plan refused to claim complete coverage. Diagnostic sharing collapses 204,830 method occurrences to 18,356 distinct methods, saving 186,474 duplicate occurrences in that selection. This is a count of matching methods, with no measured wall-time reduction. Checks with special timing and individual task evidence remain separate.

The private shadow clone of the pinned tree took 4.01 s including checks and occupied 411 MiB before disposal. Its source refs, worktree list and status matched before and after. Keep these copies serialized under disk pressure. See [lane review](docs/LANE_REVIEW.md) for the intake and wait counts.

## December 18 UTC · Pinned restart and measured output

441 combined checks passed before advancing local integration to 542f0709f4. Release 4046 passed its preliminary checks and entered the complete suite. Follow-up fixes await integration in a separate checkout. [Handoff](HANDOFF.md) sets a fixed boundary for the first supervised trial. [Decisions](DECISIONS.md) gives test counts and individual reversal instructions.

Across the adjacent days ending at 21:58 UTC, verified completions **fell from 39 to 3**. Step p50/p95 went from 71/53,355 to 29/1,741 ms. Logged tokens per close went from 4,696,151 to 20,540. Step errors went from 2.05% to 0.047%. Repeat launches went from 25% to undefined because no builder launched. Observed stalls were zero in both windows. The later activity was supervised recovery. [Baseline](docs/BASELINE.md) gives the denominators. We have no evidence of autonomous speedup, 500 verified deliveries per day or frontier model parity.

Next milestones are a protected single builder with independent checks, a supervised hour of Sampo-only work, and an uninterrupted day with stable usage and delivery accounting.

## December 18 UTC · Release 4003 and the next batch

All 377 combined checks passed before advancing locally to 6b9c8b6268. Its preflight passed. The full release was interrupted after an independent check found the missing command reference. T-10858 has no new verdict. The [machine sample](docs/BASELINE.md) shows a 3,378 MiB peak without a pressure breach. The next batch moves this doctor check ahead of the suite, corrects planner ownership and retry decisions, and refuses benchmark gains on different inputs. [Decisions and rollback](DECISIONS.md) give the separate tests.

A reproduced one-slot stall now resumes work on the first tick after a planner refusal. The verified delivery count and model capability remain unproven for this batch. Next milestones remain a green full release, a supervised Sampo-only train and an independently counted unattended day. No broad restart or paid model test.

## December 18 UTC · Corrective pass after e9ebb13ff7

The protected preflight stopped on stale embedded prompts, an unreported task list cutoff and an unclassified argv reader. I reverted all three changes on the repair branch, corrected them and added the three failing classes to the combined check. The verification obligation remains open. No additional delivery credit.

Two pipeline defects reproduced in isolated Git fixtures. A failed HEAD read admitted a checkout as merged. A writer-free retry made one writer call. Both now stop safely and use zero unnecessary writer calls in the fixture. The [CSV experiment](docs/BASELINE.md) reduced peak RSS 60.2% for 100,000 rows. The [decision log](DECISIONS.md) gives the checks and rollback for each change. These are component gains. The full release, supervised trial and unattended day remain outstanding.

## December 18 UTC · Guarded recovery after 3950

Release 3950 on 9e63f0379c stopped after 234 seconds in preliminary checks. The read-only oversee command correctly emitted no usage row. I reproduced its exact name as the only mismatch and fixed the expectation. T-10858 remains uncredited until a complete new pass with six diagnostics. The runner and automatic wakeups remain held.

The [memory comparison](docs/BASELINE.md) shows peak process use down 69.6% in a full census and 65.0% in a close check, at about one additional CPU second each. All results matched. A separate 130-test group passed under the low memory limit where the old isolated run throttled. These are component results. The latest matched delivery windows still show six verified tasks in the later day with zero autonomous launches. Sustained 500/day remains unproven.

The [125-ref review](docs/LANE_REVIEW.md) supplied targeted changes for runner reservations, session guidance, partial returns, merge waits, publication locking, crash recovery and usage accounting. The pilot can now block a current severe finding after the third attempt instead of silently leaving the task active. The [commit and rollback ledger](DECISIONS.md) lists each change. Original refs and task reviews remain separate. Next prove the integrated release, run a small supervised Sampo-only workload, then measure a full unattended day with independent verification.

## December 18 UTC · 20:54 window and cache repairs

The latest [adjacent windows](docs/BASELINE.md) measured **11 to 6 verified tasks per day**. Closes fell from 45 to 12. Step p50/p95 moved from 62/49,928 to 28/1,896 ms. Recorded tokens per close moved from 5,191,447 to 15,405 and errors from 1.67% to 0.049%. Retries were 7/26 then 0/0, with zero ledger stalls in both. The latest window had no autonomous launches. The workload changed and the last verifier was interrupted. The target of 500 verified tasks per day has not been demonstrated.

The local integration at ba61827fc4 passed 246 combined checks. Seven inbox requests now have explicit plans and thirteen criteria in total. The guarded release is still owed. In a constrained real-cache read the old decoder exhausted its 530 MiB data allowance. The repaired reader loaded all 5,711 classes at 164 MiB peak RSS. A one-class update to an isolated 900-class sample fell from 768 to 131 ms (83% less wall time) and CPU from 444 to 90 ms. Decoded results matched. This was one paired cache measurement. The lookup for T-9983 still selected 1,338 test files across 10 changed paths, so retain full verification before closing it. The [decision log](DECISIONS.md) gives the separate rollback steps.

## December 18 UTC · Recovery checkpoint at 20:46

The workstation rebooted after a kernel out-of-memory event. Release 3864 on a11b2f6234 has no verdict. T-10858 is still verifying. The prior green release remains 3750. **No autonomous throughput gain is established.** The last matched 24-hour windows below remain the reference. The new fixtures and task plans do not add deliveries to that comparison.

[Diagnosis](docs/DIAGNOSIS.md) identifies how Sampo's admission guard became ineffective. The repair branch restores the 6,144 MiB floor and 10% memory pressure ceiling after discovery. A cold 5,000 MiB replay changed from admitted to held. Real kernel limits and a synthetic interrupt were tested separately. Only a future full workload can establish peak memory and wall time under the new ceiling.

The inbox replay retained a genuine duplicate and went from three unrelated joins to zero. Four further daily matching and fold checks went from false positives to none. [Fourteen historical requests](docs/LANE_REVIEW.md) still need reconciliation. A 21-test fixture fell from 1.096 to 0.210 seconds in one paired run, about 81% less time for that fixture. No model purchase, API inference, bulk completion, forced merge or restart occurred during this recovery.

See [rollback details](DECISIONS.md) and [restart conditions](docs/FIX_PLAN.md). The next three milestones are a guarded strict release with native receipts, one supervised Sampo-only hour after a bounded trial, and a measured unattended day. The estimated capacity of the earlier release remains below the target for trains of 15 deliveries.

## December 18 UTC · Verified release and supervision

Release 3750 passed on 99bb2d70ce. The earlier red runs, fixes and rollback commands below are historical. The cold run and six diagnostics took 52m14s in total. Sampo reconciled 45 checks for 40 tasks. A post-merge record, task evidence and a verified delivery answer different questions. At this cadence one serial verifier can process at most 27.57 releases per day. Reaching 500 needs 19 verified deliveries per release at full utilization, or 23 at 80%. A 15-delivery train tops out near 414 per day before overhead.

[Matched windows and counts](docs/BASELINE.md) ending at 19:19 UTC on December 17 and 18 measured 11 to 15 verified tasks per day (+4), 36 to 18 closes, p50/p95 steps from 52/37,797 to 28/1,916 ms, tokens per close from 8,568,730 to 10,270, errors from 1.20% to 0.05%, retries from 9/30 launches to 0/0 and stalls from one to zero. The second window had no launches. The assisted work and the missing inference load preclude attributing those changes to a faster model or scheduler. There is no autonomous speedup or price comparison yet.

T-13054 passed five mutation checks. A third explicit acceptance check confirmed one shared read across active and archived tasks. T-8261 passed the cleanup and lease checks, with a residual linkage warning about lanes.py. Both require later linked verification. T-8198 and T-14302 have checked behavior but ordinary grades and follow-ups T-14689 and T-14690. Exclude them. T-4881 passed a native finish. T-10858 reached verifying after a strong finish. T-14275 remains held following an independent Unicode counterexample. None of these descriptions add extra deliveries to the measured windows.

Next ship proof reuse on the release path, run the guarded canary and supervised hour, then measure 24 unattended hours with paired model comparisons as a separate control. See [milestones](docs/ROADMAP.md), [remaining checks](GAPS.md) and [rollback by change](DECISIONS.md).

## December 18 UTC · 16:50 checkpoint on 9021e782ae

| Rolling 24 h ending at 16:50 UTC | Dec 17 | Dec 18 |
|---|---:|---:|
| Verified unique tasks / all closes | 7 / 25 | 26 / 26 |
| Starts / launches | 28 / 37 | 0 / 0 |
| Verified from starts in window | 0 | 0 |
| Timed steps | 5,884 | 4,079 |
| Step p50 / p95 in ms | 62 / 38,844 | 28 / 1,995 |
| Reported tokens per close including cache | 15,397,733 | 7,209 |
| Reported tokens per verified result including cache | 54,991,903 | 7,209 |
| Step errors | 75 (1.27%) | 2 (0.05%) |
| Readmissions / launches | 16 / 37 (43.24%) | 0 / 0 (undefined) |
| Stalls | 1 | 0 |

The current window gained 19 verified results compared with the previous one. All 26 were supervised completions of prior work. The previous window excluded 12 closes with outstanding checks, four weak closes and two later refusals. The scheduler hold changes the workload. Lower latency and recorded usage cannot establish a speedup or saving per newly built task. The spend ledger excludes recovery sessions.

The operating gap is 474 verified tasks per day. At 2,696 seconds per release and continuous service the target needs 15.6 unique deliveries per release even before diagnostics, retries and review. The latest cold run is still pending. The current inventory has 3,681 open nondeferred tasks, 882 visible inbox entries and 169 unmerged task tips. The latter two overlap task records. Six inbox entries have criteria. No synthetic test has been counted toward the target.

The [repair log](DECISIONS.md) covers measured write avoidance, recovery, admission and usage fixes with reversal instructions. [The updated lane review](docs/LANE_REVIEW.md) covers the historical branches. Next milestones are a released and reconciled batch, a scoped two-worker canary with an hour of observation, and an unattended day with individual evidence. Keep the earlier runner and launcher stopped.

## December 18 UTC · Release 3537 on 9af83dff1e

The 15:33:04–16:18:00 UTC release took 2,696 seconds. Its cold suite a4f2bd176d793fed reached 37,259 tests in 5,726 classes. No classes were cached, joined or omitted. It failed 22 jobs across 21 classes in 2,525.5 seconds, using 19,068.34 CPU seconds, 846,593 Git launches and 90,894 CLI launches. At the previous checkpoint the suite took 2,622.7 seconds with 57 failing classes. The new run is 97.2 seconds shorter on a different workload and machine load. Both releases failed. All 45 records and the six further diagnostics remain outstanding.

Across 253 ten-second samples the median one-minute load was 12.71, peak 20.12. Median available memory was 14,794 MiB with minimum 11,384 MiB. Median concurrency was eight. At the observed time before diagnostics, 500 verified tasks per day requires at least 16 unique deliveries at every cycle. A fresh attempt must first clear the combined test and retain the code, evidence and review gates. See [the failure breakdown](docs/DIAGNOSIS.md) and [per-fix tests and rollback](DECISIONS.md).

The two parallel train fixtures reproduced six conflicts involving only CHANGELOG.md. Both now close with a fresh check. The Git filter regression exposed a separate false pass and now refuses it. No task was counted for these tests. The most recent measured delivery windows below are supervised.

## December 18 UTC · 15:51 integration checkpoint

Build 9af83dff1e passed 1,098 tests in eight groups before its fast-forward. Release 3537 passed the initial screen and is in the full run. The 45 pending records, six diagnostics and native task results remain open. The later repairs are separate from this build.

[Controlled trials](docs/BASELINE.md) passed 42 scripted tasks and three interruptions. Two workers took 23.1% longer than one on matched trivial cases. [Train analysis](docs/DIAGNOSIS.md) found nine empty trains among 19 attempts and two excluded lanes missing from the slowest gate alert. The repair branch now times the missing intervals, rejects incomplete union evidence, preserves concurrent edits, checks file attribution and tightens the CLI and handoff checks. See [decisions](DECISIONS.md) for tests and rollback. Use the adjacent live windows below for verified output. No model speedup, unattended restart or 500-per-day result is claimed. A further 73 source, launch, proof and inventory checks passed at b8bead92e0.

## December 18 UTC · Release 3446 on 8ab23d0a8f

The early screen passed. Cold run 2144e1b5e509129c ran all 37,116 tests in 5,717 classes with zero cached, joined or missing classes. It failed 57 classes in 2,622.7 seconds using 19,759.61 CPU seconds. It started Git 840,473 times and the CLI 90,605 times. The complete attempt from 14:40:24 through 15:27:19 took 2,815 seconds. All six remaining checks and 45 pending records are still due. No closure or restart was authorized by the failure.

The 263 ten-second samples showed median and peak one-minute loads of 13.43 and 23.19. Available memory reached a minimum of 8,893 MiB and median of 14,995 MiB. Three samples fell below 10 GiB. Eight test processes were active at the median. At this duration 500 deliveries per day would require 16.29 verified tasks per cycle even before diagnostics. A successful cycle with 16 deliveries each would be insufficient.

The repair branch passed all 784 integration checks through 4c19075581, then 20 further focused commits through ac3f35a5b5. These are stages on the path to a new release. [Evidence](docs/DIAGNOSIS.md) and [reversal instructions](DECISIONS.md) cover the new fixes. Use the 15:04 UTC task measurements below until the next window.

## December 18 UTC · Build 8ab23d0a8f and next batch

The two failures at 6058746e12 have targeted regressions. The integration check passed 393 tests before advancing to 11a894e15e. Release 3444 caught a stale Rust source hash on a Python hook change in 167.3 seconds, before the broad run. After 17 checks at 8ab23d0a8f, release 3446 began at 14:40:24 UTC. The full suite started at 14:43:36 UTC. At 15:14 UTC all 45 records still awaited the result and the six diagnostics. Scheduler, keeper and old Claude process remain on hold.

A separate 36 commits through 30f2024fb3 cover 22 inbox IDs. Tests on 60e546ef13 passed 735 checks. Three further changes passed groups of 28, 36 and 40 checks with overlapping coverage. In fixtures one wide failing merge screened one module instead of 390, five proposed captures scanned archives once instead of five times, and three outline parses fell to one. No task or merge credit is claimed for these tests. [Investigation and controls](docs/INBOX_REVIEW.md), [cost analysis](docs/BASELINE.md), [per-change rollback](DECISIONS.md) and [next milestones](docs/ROADMAP.md) include the remaining limitations.

| Rolling 24 h ending at 15:04 UTC | Dec 17 | Dec 18 |
|---|---:|---:|
| Verified unique tasks / closed | 7 / 19 | 30 / 32 |
| Timed steps | 5,910 | 4,066 |
| Step p50 / p95 (ms) | 62 / 38,676 | 28 / 1,995 |
| Reported tokens per close, cache included | 20,260,175 | 5,858 |
| Reported tokens per verified result | 54,991,903 | 6,248 |
| Timed step errors | 75 (1.27%) | 2 (0.05%) |
| Readmissions / launches | 16 / 37 (43.24%) | 0 / 0 (undefined) |
| Stalls | 1 | 0 |

All verified tasks in both windows started earlier. The more recent window recorded zero builder launches. Two weak closes were excluded. The earlier window also excluded eight unresolved linked checks and two later gate refusals. The lower latency and spend include the effect of suspending work. The operator sessions are missing from this spend ledger. No autonomous speed or cost improvement can be inferred. The 30 verified results cover 6% of the 500-per-day target, all from supervised recovery.

## December 18 UTC · 14:29 release result

Release 3375 on 6058746e12 ran from 13:43:27 to 14:29:16 UTC. The early screen passed. Full run ffa469a48feb4162 ran 37,045 tests in 5,709 classes with zero cached, joined or missing classes. Two failed, test_hunks.Hunks and test_lane_train.FastForwardMoment. The four prior failures were absent. The suite took 2,574.7 s and 19,362.85 CPU seconds, with 841,978 Git starts and 90,496 CLI starts. The six later diagnostics did not run. All 45 records remain unsettled and 19 linked obligations still need inspection. No live task credit came from this attempt.

In 258 ten-second samples median and peak load were 13.21 and 18.54. Minimum available memory was 11,937 MiB, median 15,606.5 MiB, and median observed concurrency eight test classes. There were zero samples over load 24 or below 10 GiB available. The cold suite alone would require 14.9 real verified deliveries per cycle to sustain 500 per day. Including the preflight took 2,749 s and requires at least 16 on average before adding any other serial overhead. A count of checks for past merges is not a count of delivered tasks.

| Adjacent 24 hours ending at 14:24 UTC | December 17 | December 18 |
|---|---:|---:|
| Unique verified / closed | 7 / 17 | 32 / 34 |
| Timed steps | 5,910 | 4,060 |
| Step p50 / p95, ms | 62 / 38,676 | 28 / 2,059 |
| Reported tokens per close including cache reads | 22,643,725 | 5,513 |
| Timed step errors | 75 (1.27%) | 2 (0.05%) |
| Readmissions / launches | 16 / 37 (43.24%) | 0 / 0 (undefined) |
| Stalled tasks | 1 | 0 |

All verified results in both windows came from previously started work. In the later window no builder launched, two weak closes were excluded and the supervising sessions' costs were missing. This measures supervised recovery. The lower latency and token figures cannot establish autonomous acceleration or model savings. Three verified results shifted into the earlier window since the 13:39 sample.

**Backlog.** At 14:24 there were 3,707 open or deferred records, 851 queue entries, 882 visible inbox entries, 68 verifying, 22 pending close commits and 169 unmerged task tips. Counts overlap. Only four unmerged tips had a current return. Six inbox entries had criteria. The rest require proof, planning, owner review or a distinct decision on the request.

**Measured repair results.** The 144-commit Git lookup went from 983 ms to 41–72 ms, the synthetic builder return from 78.7 to 33.9 ms and warm friction reads from 120.85 to 3.18 ms. Denial retries in the nested reviewer fixture fell from six calls to two for transient refusals and from three to one for deterministic refusals. A nonzero repair can no longer supply a pass from partial markdown. The two-worker trials completed 2 and 25 scripted tasks in 17.432 s and 133.622 s. No live model test, unsupervised day, or comparable quality or cost result is established.

**Recovery.** Preserve the operator hold and use new workers only after the safety checks. The old eight-worker keeper was separately suspended. The integration writer will compare the tested tree under both locks before advancing. See [rollback by change](DECISIONS.md), [the 24-child review](docs/INBOX_REVIEW.md), [measurement commands](docs/BASELINE.md) and [release work](docs/FIX_PLAN.md). Revert the responsible commit on a repair branch, preserve evidence, and repeat the focused checks and release before integration.

The next three milestones are a complete cold release with individual task proofs, a bounded two-builder run with a supervised hour, and a measured unattended day with the same verification definition.

## December 18 UTC · Release 3307 and repairs through 939844b57c

Release 3307 on f8d625f45d reached all 5,709 classes and 37,014 tests, with zero cached, joined or unrun classes. The strict probe started at 12:50:26 UTC. The full suite ran from 12:52:40 to 13:34:34 (2,512.9 s, 18,839.58 CPU s). Run `3ea5a3c5b0fcc689` cleared the previous four failures but reported four new ones. No subsequent diagnostic ran. All 45 records and 19 linked obligations still need proof.

Two scanners interpreted a comparison with a worker command as launching Claude. The CLI dispatcher expected a gating flag absent from a fake parser result. A card wrapper had no users. The four relevant classes now run at the front of each batch. Their combined replay with the release selector and prompt inventory passed 62 tests in 40.5 seconds on the repair branch. That timing is for a subset. A repeat of the same defects should be caught before spending another 42 minutes in the full suite.

| Adjacent 24 hours ending at 13:39 UTC | December 17 | December 18 |
|---|---:|---:|
| Unique verified / closed | 4 / 14 | 35 / 37 |
| Timed steps | 5,910 | 4,056 |
| Step p50 / p95, ms | 62 / 38,676 | 28 / 2,059 |
| Reported tokens per close, including cache reads | 27,495,952 | 5,066 |
| Timed step errors | 75 (1.27%) | 2 (0.05%) |
| Readmissions / launches | 16 / 37 (43.24%) | 0 / 0 (undefined) |
| Stalled tasks | 1 | 0 |

These are supervised windows. All 35 verified results in the second came from earlier work. Two weak closes were excluded. Zero launches means no estimate of autonomous speedup or cost. Two verified results aged out since the 12:48 cut. The 500/day goal requires 20.83 verified deliveries per hour.

See [measurement coverage](docs/BASELINE.md), [individual repairs and reversal order](DECISIONS.md) and [current release plan](docs/FIX_PLAN.md). The next three milestones are a complete cold release with task proofs, a measured two-worker Sampo canary and supervised hour, then a controlled unattended day. A full release and a task close are separate claims.

## December 18 UTC · Release 3244 and candidate through 538c4c5204

The release on d56a3662ce ended at 12:41:16 UTC with four failed classes in 36,903 tests. Run 8d51d53f666fd455 left all 45 records pending. No supplemental diagnostics ran. An environment lookup triggered two inventory failures, two implicit Git exit checks triggered one and a cold command scan timed out. The repaired candidate passed 107 combined checks. Fresh release verification is still required. The corrected population includes 22 verifying tasks in the release, with 12 reporting only an audit requirement on the initial dry screen.

| Adjacent 24 hours ending at 12:48 UTC | December 17 | December 18 |
|---|---:|---:|
| Unique verified / closed | 4 / 12 | 37 / 39 |
| Timed steps | 5,910 | 4,050 |
| Step p50 / p95, ms | 62 / 38,676 | 28 / 2,059 |
| Reported tokens per close, including cache reads | 32,078,610 | 4,806 |
| Timed step errors | 75 (1.27%) | 2 (0.05%) |
| Readmissions / launches | 16 / 37 (43.24%) | 0 / 0 (undefined) |
| Stalled tasks | 1 | 0 |

All 37 verified results in the second window came from earlier work. Two weak closes were excluded. No agent launched in that window. These supervised counts give no autonomous speedup or model cost per delivery. The 500/day target remains unproven.

A pinned cold `wired` scan fell from 14.771 to 7.038 seconds, 52.4% less wall time, with all 1,328 rows and 6,173 status entries identical. One core, one pair, about 1.03 GiB peak memory. Median complete map build time fell 36.8% in three pairs. The controlled comparisons and coverage limits are in the [baseline](docs/BASELINE.md). The [decision log](DECISIONS.md) gives regression checks and rollback per commit.

The 12:48 build had 3,681 open tasks including 882 inbox items, 26 additional deferred items, 170 unmerged task tips and 19 linked obligations. At exactly 500 unique deliveries per day and zero new intake, 3,681 tasks would take 7.36 days. There is no measured completion date. The [next milestones](docs/ROADMAP.md) are release verification, measured queue delivery and a bounded autonomous trial.

## December 18 UTC · Recovery after the 11:33 check failure

Release 3157 ran 36,693 tests without a failing class. SessionStart then exceeded the required p95 limit by 18.2 ms. A new detached screen passed at 147.0 ms after a change to Git index validation, 12.6% below the earlier p95. Median time went up 6.9 ms. A single screen cannot demonstrate a sustained improvement. The next full release must still clear all 45 pending records. Reconcile 19 linked obligations separately. The 19 integrated task tips are a different set. The inbox contains 882 captured items, included in 3,681 open tasks. Of those inbox items six have criteria.

| Adjacent 24 hours ending 11:37 UTC | Dec 17 | Dec 18 |
|---|---:|---:|
| Unique verified / closed | 4 / 11 | 37 / 40 |
| Timed steps | 5,910 | 4,020 |
| Step p50 / p95, ms | 62 / 38,676 | 28 / 2,102 |
| Reported tokens per close, including cache reads | 34,994,847 | 4,686 |
| Step errors | 75 (1.27%) | 2 (0.05%) |
| Readmissions / launches | 16 / 37 (43.24%) | 0 / 0 (undefined) |
| Stalled tasks | 1 | 0 |

These are supervised recovery windows. All 37 verified completions in the second window came from outside its launch cohort. Three weak closes were excluded. The second window had no launches and gives no autonomous throughput, model cost or speedup estimate.

The [baseline](docs/BASELINE.md) includes the cold, sparse and clean comparisons. The [decisions](DECISIONS.md) give individual rollback paths, including reversing merge commits on parent one. [Roadmap](docs/ROADMAP.md) gives the three next milestones. The local-model hold and the stale suspended sessions remain in place.

## December 18 UTC · Candidate after the 10:35 failure

**Release still pending.** The run on 168a7ee1d4 executed 36,655 tests. Seven classes failed. All 45 post-merge records and 19 linked obligations still need proof. The [baseline](docs/BASELINE.md) covers timestamps, load and reproduction. [Diagnosis](docs/DIAGNOSIS.md) maps the seven classes to four causes. The new preflight exposes the three hook inventories early. A native subset found all three failures in 3.6 seconds, then passed in 3.5 seconds. This estimates detection time for that subset alone.

| Adjacent 24 hours ending at 10:39 UTC | Dec 17 | Dec 18 |
|---|---:|---:|
| Verified / closed | 4 / 11 | 37 / 40 |
| Step p50 / p95 in ms | 62 / 38,676 | 28 / 2,102 |
| Reported tokens per close | 34,994,847 | 4,686 |
| Timed step error rate | 1.27% | 0.05% |
| Readmissions per launch | 43.24% | Undefined (0 launches) |
| Stalled tasks | 1 | 0 |

Supervised recovery explains the later mix. No new launch delivered verified work in either window. External assistant spend is unmeasured. The later rate is 7.4% of the 500/day objective and does not demonstrate autonomous capacity.

The candidate reconciles 19 historical references, including 12 task tips, with no new task credit. It also rejects reviews invalidated by new files or same-tree commits, pins an explicit local profile during isolated evaluation and reduces Git calls in 17 acceptance cases from 6,126 to 5,748 (6.17%). [Decisions](DECISIONS.md) lists the commits and reversals. The [next three milestones](docs/ROADMAP.md) are a complete release receipt, verified delivery through a train and a measured two-worker canary.

On 156e46b6b the native runner passed all seven original classes plus two additional drill classes, 72 tests in 29.0 s. This is the focused replay only.

## December 18 UTC · 09:48 candidate after the failed release

The last complete attempt took 42 minutes 44.5 seconds of suite time. Five classes failed. The [18 failures](docs/DIAGNOSIS.md) are reproduced and addressed. The five classes now pass together in the focused run. The live release remains outstanding. Keep the original 45 pending records and 19 linked obligations. No task was credited by the failed run.

The candidate through d01b376fe includes 55 commits since d2b7deb889, 27 on the first-parent path. [Decisions and rollback](DECISIONS.md) cover the fixes by revision. [Measurements](docs/BASELINE.md) include the browser check, hook CPU, release resource samples and the earlier two-day comparison. None establishes a new autonomous daily rate. The [next three milestones](docs/ROADMAP.md) remain release, an audited train, and a measured isolated two-worker trial.

## December 18 UTC · 08:56 integration candidate

The uncached release test on 07c9690e4 finished at 08:54:35 UTC. Run ac898f2912291fef executed 36,491 tests across 5,660 classes. Failing classes fell from 25 to two. There were ten failures in test_lanes.RedFirst and eight in test_lane_brief.WorkingSet. All 45 post-merge obligations and 19 linked obligations remained. The six supplemental commands did not run. A red suite awards no deliveries.

The branch through 2a68c1ddc restores the project argument on two local writer paths, including the review path missed by the wider suite. Its focused replay passed 109 tests. It includes the earlier 1,180-test combination plus the separately tested worker output and prompt changes. See [measurements](docs/BASELINE.md) for the 9.3% prompt CPU improvement, [diagnosis](docs/DIAGNOSIS.md) for the missing writer calls and [decisions](DECISIONS.md) for costs, tests and rollback. The next step is to rerun all obligations on the new revision, then test real delivery and a limited worker canary. Keep the standing hold until publication, proof and operating limits are established.

## December 18 UTC · 08:37 repair branch

The tested branch through 3ec9f6d10 contains 29 commits since 07c9690e4, 16 on its first-parent path. The release suite on 07c9690e4 started at 08:01:59 UTC. It cannot certify the newer branch. No private rehearsal counts towards the previous delivery totals.

* The T-8000 dry finish fell from 29.95 to 8.66 seconds. A complete wiring scan fell from 26.965 to 19.997 seconds with the same 6,132 statuses and 1,448 findings. [Baseline](docs/BASELINE.md) includes CPU time, peak RSS and the comparison digest.
* Tests now distinguish failed imports and setup from behavioral failures. Replanning and direct edits preserve approvals and prior evidence. A one-call finish can identify an existing regression test in a credited repair. Exact receipt reuse leaves missing linked modules and the second class sweep to run. The isolated selections for three tasks covered 333, 317 and 541 paths respectively, with overlap. Production savings from that change have not yet been measured.
* The non-code checks require actual outputs for documents, analyses and operations reports. A message needs an existing outbox decision. The build census now follows all 11 installed book links and retains usage counts. No external action or inference launch was performed.

The [decision table](DECISIONS.md) gives verification and rollback per change. The [remaining gaps](GAPS.md) include workspace isolation, production message creation and host configuration evidence. Next come a release with measured remaining checks, one live reviewed train and a controlled two-worker trial. The goal of 500 verified deliveries in a day remains unproved.

## December 18 UTC · 07:57 rolling measurements

| Sampo observations in adjacent 24-hour windows | Dec 16–17 | Dec 17–18 |
|---|---:|---:|
| Unique closes / verified deliveries | 11 / 4 | 40 / 37 |
| Launches / distinct tasks / verified from those starts | 37 / 28 / 0 | 0 / 0 / 0 |
| Timed tool steps | 5,910 | 3,974 |
| Tool step p50 / p95 in ms | 62 / 38,676 | 28 / 2,102 |
| Failed timed steps | 75 (1.27%) | 2 (0.05%) |
| Readmissions per 100 launches | 43.24 (16/37) | undefined (0/0) |
| Tasks with a recorded stall | 1 | 0 |
| Recorded tokens / closure | 34,994,847 | 4,686 |
| Recorded tokens / verified delivery | 96,235,830 | 5,066 |
| Cache reads / total recorded tokens | 350,601,479 / 384,943,321 | 74,205 / 187,442 |
| USD in Sampo usage rows | 40.9993 | 0.092 |

Run `python3 -B scripts/sampo_flow.py --start 2026-12-17T07:57:00Z --end 2026-12-18T07:57:00Z --steps --trees --contracts --inbox --batches` and subtract one day from both dates for the earlier interval. The later 37 were supervised deliveries of prior work. No new launch in either cohort earned a verified delivery in the same window. The task mix and scheduler hold preclude attributing latency or spend differences to model improvements. Token ratios divide aggregate recorded activity by closes. Thirteen of 631 earlier usage rows lack prices and 23 lack tokens. All 35 later rows have both fields. The figures exclude unmetered work by outside assistants.

At 07:52 the local integration moved to 444f8c88b. Two explicit waits now point to the four original prerequisites, removing the T-14235 closure cycle. The ten [unsupported inbox alerts](docs/INBOX_REVIEW.md) were recorded as mistakes. No lessons were removed and no completion was credited. The new inventory holds 3,680 open tasks plus 26 deferred, 491 unmerged refs, 936 checkouts, 45 merge records and 19 linked deferrals. The 881 inbox entries are part of the open count. The scheduling graph has 2,631 open units including 227 batches and zero cycles. The raw unbatched graph separately flags 42 rows.

At 07:54:58, the precheck on 444f8c88b stopped before starting the suite. The runner guard caught the new state assignment. That edit was reverted. All 340 checks passed after moving isolation to the verifier's launch boundary. See [decisions](DECISIONS.md) for rollback. The full cold receipt remains outstanding.

## December 18 UTC · Release retry after 07:44

The run of 81721e011a ended with 25 failing classes out of 5,650. The 36,412 test executions used 18,229.64 CPU seconds in 3,130.6 wall seconds. The runner marked partial coverage. Its slowest class, test_gpu_turn.Turns, took 120.9 seconds. Isolating shared state restored that class and the associated Ollama tests without changing scheduling. All 25 failing groups and the added environment and naming checks passed a combined 321-test replay on the repaired branch. The parent recorded its normal CPU accounting. The test classes left no model, installer or task records in the shared directory. The replay is a screen before another uncached run. Keep the 45 pending records and all task counts separate. [Decisions and rollback](DECISIONS.md) identify the individual repairs.

## December 18 UTC · 07:39 throughput and worker evidence

At 07:38 UTC the previous seven days of Sampo land_train events yielded 25 lanes in 15.52 train-hours across 28 trains. Fourteen of 27 trains that tried at least one lane landed one. That is **1.61 lanes per train-hour**, below the 49.6 objective in T-10604. The previous and corrected implementations agree on the observed input. None of the 68 distinct landing tips could be matched to a retained exact uncached whole-suite receipt. Lack of a retained match leaves the result unknown. The count of lanes cannot establish verified tasks per day.

On fixtures, a misleading 80.4 lanes per train-hour became 3 after validating time bounds. Of 41 distinct landing tips incorrectly credited from a mismatched or missing tree, zero were credited after the correction. Supplying a single correct pair confirmed exactly one. The T-10604 acceptance selection passed 21 checks. Keep the original conflicting return and review distinct from the recovered implementation.

The [inbox audit](docs/INBOX_REVIEW.md) found ten mistaken alerts. The [dependency check](docs/LANE_REVIEW.md) exposed a cycle missed by the ordinary scheduling graph. Local-only CLI trials created two distinct commits with verified trees on two isolated fixture tasks and left both under review. No production work, model capability increase or autonomous task delivery is claimed by these tests.

The uncached run at 81721e011a was still active at this checkpoint. Additional repairs through a265707f32 were tested separately. See [decisions and rollback](DECISIONS.md) for the checks and limits. The next three milestones are the corrected full release run, native pilot closures and a controlled two-worker trial before the full-day measurement.

## December 18 UTC · Verification and background work through 07:12

The local build at 81721e011a has 45 merge verification records covering 40 tasks. Its original suite started at 06:52:15 UTC and was still running at 07:12. Its 06:49:56 inventory contained 3,690 open tasks, 26 deferred and 891 visible inbox items. The 491 local refs outside the build include 201 task branches. Neither the checkout count of 936 nor the 19 linked deferrals is additional task backlog. See the local inventory and [baseline](docs/BASELINE.md).

**What changed on the repair branch.** A detached cost sweep read about 615 MB and reached 547,208 KiB RSS on the held host. The observer, timer and concern fixes guard launches during holds and leave due work eligible. The steering regression selection passed 445 checks. One read of the same 898 concern summaries fell from 8.226 to 2.394 seconds with identical output. All 364 related checks passed after isolating that cache. These are overlapping test selections. The [decisions](DECISIONS.md) list individual reverts and failed variants.

**Verification risk.** A separate run reproduced three prompt inventory failures and an outdated deadline mock on the build's code. The repairs, an earlier inventory check and local-only launch changes are separate from the active run. The new cycle audit found two prerequisite edges feeding back into written completion checks. Its simulation preserves all four checks. No tasks were closed on the strength of these diagnostics.

## December 18 UTC · Rolling delivery evidence at 07:14

| Sampo measurement per 24 hours | Dec 16–17 | Dec 17–18 |
|---|---:|---:|
| Unique closures | 11 | 40 |
| Verified deliveries | 4 | 37 |
| Agent launches / unique launched tasks | 37 / 28 | 0 / 0 |
| Verified from that launch cohort | 0 | 0 |
| Measured tool steps | 5,910 | 3,967 |
| Tool step p50 / p95 in ms | 62 / 38,676 | 28 / 2,102 |
| Failed timed steps | 75 (1.27%) | 2 (0.05%) |
| All recorded tool and tool-failure errors | 207 | 65 |
| Readmissions per 100 launches | 43.24 (16/37) | undefined (0/0) |
| Distinct tasks with a recorded stall | 1 | 0 |
| Recorded tokens / unique closure | 34,994,847 | 4,686 |
| Recorded tokens / verified delivery | 96,235,830 | 5,066 |
| Cache reads / total tokens | 350,601,479 / 384,943,321 | 74,205 / 187,442 |
| Recorded USD / spend rows | 40.9993 / 631 | 0.092 / 35 |
| Unpriced rows / missing-token rows | 13 / 23 | 0 / 0 |

Each interval begins and ends at 07:14 UTC. Use scripts/sampo_flow.py with --start and --end in UTC and --steps --trees --contracts --inbox --batches. Two earlier closures failed a subsequent gate, one was weak and four still lacked linked proof. Three later closures were weak. The error rates count only timed tool events with ok false. The broader failure count includes tool_fail events. Tool latency excludes unmeasured steps and is a proxy for agent latency. Readmissions count run_readmit.

The latest interval saw zero scheduler launches and zero run sessions. All 37 verified deliveries came from earlier or independently started work. The previous interval had 38 run sessions. Neither period attributes operator time or this recovery session's model spend to individual tasks. Usage is the recorded Sampo-window total divided by closures or verified deliveries. The changed workload prevents a per-model cost, capability or autonomous speedup claim.

The [next three milestones](docs/ROADMAP.md) are shared verification, the cycle split and first independently reviewed train, then a bounded local trial. The machine-wide local-model switch remains off. No live model comparison or unattended day was run in this interval.

## December 18 UTC · Local pause integration and release verification

At 06:33 UTC, 45 merge records across 40 tasks still required a complete shared post-merge run. Neither an isolated test pass nor historical reachability closes a task. The paused scheduler made no new autonomous deliveries. The 06:30 snapshot had 3,690 open briefs and 26 deferred, including 891 visible inbox items within 1,648 captures. Of the other open briefs, 1,599 were planned, 237 active, 138 blocked and 68 verifying. Active is a stored status. It does not count processes.

The 696af377ed integration passed 173 selected checks. Scoped holds now apply to session queues and the mapped launches. A late refusal preserves both original queued messages in order and consumes no turn. The two-second watch test used a simulated clock. Three old release setups now exercise both agent refusal and operator release. Two initial verification environments exposed a compiler ownership mismatch and an eager guard import respectively. No waiver or task credit followed. See [the decisions](DECISIONS.md) for the rollback order and exact causes.

The unbuilt source measurement on the combined branch took 388.2 ms for one instrumented first SessionStart. After the train build four fresh scratch projects took 152.4, 113.6, 111.9 and 112.5 ms for their first event. The build itself took about three seconds per reset. A separate 20-sample benchmark on 696af377ed reported 77.2 ms median and 191.1 ms p95 wall time. It passed the existing busy-host CPU rule at 24% CPU pressure. Wall time still exceeded 150 ms. Doctor skipped timing at 12% pressure. No sustained latency gain can be inferred from that pass.

## December 18 UTC · Guard replay and pending work after b4427d1b0a

The 06:03:23 UTC fast-forward brought 34 commits and 25 changed files to local foreman/build. Its tested tree was 1edfb2b2f7236cf9e49f7633b843819d229fef91. It contains the four supervised lane tips for T-7318, T-9983, T-10858 and T-13679 plus new fixes for T-12151, T-8617 and the shell guard. The 285 cross-checks, 52 sandbox and outbox tests and 126 native connector and writer tests overlap. They should not be added as distinct tests or deliveries. Claude's earlier 6,990-test affected run failed test_connectors_outbox.Outbox under load. It spent 397 of 518 seconds waiting for slots. The same class passed separately on both the lane and combined tree. The cause remains unproven.

| Isolated Sampo guard replay | Original | d21f745ddd |
|---|---:|---:|
| Seconds for the same 5,000 calls | 765.6 | 242.1 |
| Newly allowed / newly blocked among historical matches | 0 / 0 | 0 / 0 |
| New calls without a historical label | 4,999 | 4,999 |
| Drift among 131 labelled cases | 0 | 0 |

The run took 523.5 seconds less, a 68.4% reduction. This was one run per revision with different competing workloads. It does not establish equal decisions on the 4,999 unlabelled calls. The regression tests pin duplicate findings, public exceptions, a dangling link and a retargeted symlink. Full details are in docs/BASELINE.md. No scheduler throughput is inferred.

At 06:04 UTC native task prove recorded red and green for the T-7318 Decide and T-13679 SessionTier selectors on the actual task branches. A separate isolated native check at 06:09 UTC passed installation round trip, Claude UI plugin tests and workflow lint on b4427d1b0a. These checks cannot settle the 45 pending post-merge records. Each requires its own matching coverage by a whole run and six supplemental checks. No scheduler restart, task credit, push or paid launch followed from this batch. The count of 202 local foreman/T-* tips outside trunk is a branch count, not a count of merge-ready tasks.

## December 18 UTC · Measuring the held scheduler through 05:40

| Two adjacent 24-hour windows ending at 05:40 UTC | December 17 | December 18 |
|---|---:|---:|
| Unique verified deliveries / unique closes | 4 / 11 | 37 / 40 |
| Distinct launched tasks / verified from those launches | 28 / 0 | 0 / 0 |
| Timed steps | 5,838 | 3,690 |
| Step p50 and p95 in milliseconds | 64 and 38,946 | 27 and 1,438 |
| Tokens per close | 34,615,348 | 108,553 |
| Tokens per verified delivery | 95,192,208 | 117,354 |
| Step errors | 75 (1.28%) | 2 (0.05%) |
| Readmissions per session result | 16 / 38 (42.11%) | 0 / 0 (undefined) |
| Stalled tasks | 1 | 0 |

The recent window has **zero scheduler starts**. The 37 verified closes came from earlier work under supervision. This is 7.4% of the 500/day target. The step mix changed. These observations cannot predict unattended speed or cost. Three weak closes received no credit. The visible inbox decreased from 893 to 889 as four captures entered planning or active work. All 3,688 open tasks remain in the status inventory, alongside 26 deferred tasks.

The spend log contains 380,768,833 tokens in 623 earlier rows and 4,342,104 in 40 recent rows. The latter include 3,531,049 cache reads. The earlier sample missed 23 token counts and 13 prices. Recorded costs of $39.97 and $1.11 are incomplete and exclude independent agent sessions. The ratio uses each window's recorded tokens across all work. Dividing it by the prior backlog's closes cannot establish the cost of building a new task.

Use `python3 -B scripts/sampo_flow.py --start 2026-12-17T05:40:00Z --end 2026-12-18T05:40:00Z --steps --trees --contracts --inbox --batches` and shift both dates back one day. The private snapshots are flow2760.json and flow2761.json. The earlier 04:59 results below used flow2732.json and flow2733.json.

### Subsequent engineering measurements

* d864c36333 changes only the first-parent lookup and the validation of a live landing. On 68531bd112 the same 231 active or verifying lanes returned the same 68 direct matches. Three searches took 3.860, 3.475 and 3.329 seconds before, and 0.053, 0.039 and 0.034 seconds with a fresh index per sweep. Median savings were 3.436 seconds per lookup sweep. No review or test runtime is included.
* 8e501defdb keeps a returned tip that is still on its recorded branch inside a standing batch out of builder recovery. On 205 open returns with no review or merged stop, it identified 14 such holds. The cold check took 0.296 seconds, then 0.067, 0.059 and 0.059 seconds at the same commit. A missing receipt still blocks completion.
* The T-13451 fixes in 8cf5171ae3 reduced writes across three disposable successful updates from 19 to 4. Dropping one member of a three-task batch fell from eight writes to two, ticket refresh from five to one and planning a capture from six to one. Failed replacements retain the original contract. A crash between two different brief replacements can still leave the membership inconsistent.
* 14e0dc5faf passed 277 combined checks for the T-8289 port. 3d10a01ca8 passed 192 checks for the T-14067 hook changes. d3cf7e7c6b passed 53 scanner and retry checks. 3338b10187 passed 59 guard checks and the combined guard branch passed them again. 8cf5171ae3 passed 111 checks. 6839f9ee3a passed 160 verification and landing checks. These selections overlap. No new completion credit comes from them.
* T-4881 and T-11758 entered verification with strong task checks. Their local hand merges had no post-merge records. Run `sampo lane verify ID --register-merge FULL_SHA --dry` from the clean integration checkout to inspect eligibility. Dropping the dry flag can only queue the missing checks. This never starts a verifier or grants a pass. The strict checks also require the six configured supplemental commands.

See [the December 18 decisions](DECISIONS.md) for per-change rollback, the rejected T-9983 candidate and the command isolation caveat. The next three milestones remain a complete release receipt, a bounded supervised run with stop rules and a full unattended day under the same verification definition.

## December 18 UTC · Measured delivery through 04:59:42

**Local integration at 722c828315.** The code checkpoint contains 59 commits since 07de87a65c, including 41 on the first-parent path. All 633 combined checks passed in 215.530 seconds on that exact tree. This focused run includes the four repaired pilot branches and regression checks for locks, contracts, cards, train interruptions and settings. The full cold receipt below covers only f9b1c1820b.

**One native close and four code integrations.** At 04:35:53 UTC T-10827 moved to done after both original commands and the affected checks passed. Sampo returned strong verification. That left 87 open manual closes from the earlier 88. The four pilot tasks remain active pending native review and proof. Their code is on the local build. They earn zero additional completion credit. Nothing was pushed or deployed. The first full unattended day and 500 verified deliveries per day remain unproven.

**Earlier full-suite checkpoint.** The repair branch through f9b1c1820b includes the compatibility and guard repairs. Since 07de87a65c it includes five agent branches and the integration work, 38 commits in total, of which 27 are on the first-parent path. The uncached native run on f9b1c1820b passed 36,138 Python tests in 5,626 classes and the separate UI command. It took 51 minutes 39 seconds. Receipt df14d78d8c6d9742 has zero cached, joined, unrun, failed or admission-stopped checks. Only T-14673 qualified for linked proof. Its obligation cleared, taking the total from 18 to 17. No pending merge record was credited.

**Remaining work.** 3,688 open briefs plus 26 deferred. The 1,650 captures include 893 visible inbox entries. The other open statuses are 1,599 planned, 235 active, 138 blocked and 66 verifying. A stored active state does not establish a running worker. The 201 unmerged task tips overlap these counts. The breakdown by scripts/sampo_flow.py stage is 1 acceptance mismatch, 51 changes requested, 28 outside index, 73 return missing, 10 return stale, 21 returned, 17 unbound. There are 17 outstanding linked checks. Separately, 43 pending merge records on 38 tasks require their own checks. The [lane review](docs/LANE_REVIEW.md) and [inbox review](docs/INBOX_REVIEW.md) distinguish source coverage from task acceptance.

The first column is the active reference from December 14. The other columns are adjacent 24-hour windows ending at the stated times. Recovery includes supervised integration while the scheduler was held.

| Measure | Dec 14 23:30 | Dec 17 04:59:42 | Dec 18 04:59:42 |
|---|---:|---:|---:|
| Verified deliveries / unique closes | 6 / 36 | 4 / 11 | 37 / 40 |
| Launched and closed / launched IDs | 0 / 92 | 0 / 28 | 0 / 0 |
| Timed steps | 38,769 | 5,819 | 3,084 |
| Step latency p50 / p95, ms | 111 / 96,773 | 64 / 38,953 | 28 / 991 |
| Recorded tokens / close | 7,294,911 | 33,643,557 | 374,204 |
| Recorded tokens / verified delivery | 43,769,465 | 92,519,782 | 404,545 |
| Step errors | 294 (0.76%) | 75 (1.29%) | 2 (0.06%) |
| Readmissions / session results | 54 / 121 (44.6%) | 16 / 38 (42.11%) | 0 / 0 (undefined) |
| Stalled tasks | 11 | 1 | 0 |

This is 7.4% of the daily goal. The latest launch cohort had 0 verified deliveries from 0 distinct starts. The other 37 verified results had no matching start in the window. The step error rate counts failed timed actions. The retry ratio divides readmissions by observed session results. A window with no sessions has no measurable retry rate. The time spent waiting for rollout remains outside that signal. A hold can reduce observed stalls, so this measurement cannot validate unattended reliability.

The current 14,968,147 recorded tokens include 12,416,463 cache reads. There were 0 missing token counts and 0 missing prices in 55 rows. The recorded $3.80 is partial. Token ratios divide all observed Sampo usage in a window by its delivery counts. They include failed work and exclude unknown costs. A causal speedup, model parity or a completion date for the backlog cannot be estimated from these figures.

Reproduce with `python3 -B scripts/sampo_flow.py --start 2026-12-17T04:59:42Z --end 2026-12-18T04:59:42Z --steps --trees --contracts --inbox --batches`. Move both boundaries back 24 hours for the preceding window. Snapshots flow2670.json and flow2671.json are in the private integration scratch directory. Late status changes can affect a new reading.

### Four supervised repairs on one base

All four branches started at f9b1c1820b after native planning, explicit file ownership and three criteria per task. Each was reviewed against the actual Git diff. I integrated the exact tips on a repair branch and tested the follow-up changes there. Keep the original reviews and compare the final code again before any native acceptance.

| Task | Source tip | Local merge | Follow-up in application order | Verified behavior |
|---|---|---|---|---|
| T-13679 | 29f87b0d19 | 9a0e912cfc | ecc313dd96 | Both session commands refuse malformed backups. An absent field cannot authorize settings deletion. The deliberate no-original-file case still restores correctly. |
| T-4881 | 3699f44960 | 58909b472f | 9c978fe258 | Two stale contenders cannot both enter. A killed holder releases the lock. A short PID write cannot create a live legacy marker or remove a replacement. All 39 ambient tests passed. |
| T-10858 | 883eb58b3f | 65861f03dc | cbd3cf8fef, 7dc090339a | Written values remain visible through storage faults. New audit lines survive failed truncation. A preset stops on its first audit error and the CLI signals failure. Undo, pins and the page report applied changes. All 200 settings checks passed. |
| T-11758 | 12f088988c | f87e4e386d | 114c917ff | Only an exact binding can skip the missing-scope check. An identical plan can restore the original block. A dropped child can be omitted without losing history. Conflicting signatures still fail. All 147 planning checks passed. |

For rollback create a clean repair branch at the current build. Revert the follow-up commits in reverse order, then use `git revert -m 1 MERGE` with the local merge from the same row. Keep native state, history, backups and source branches. Run the affected modules and the combined selection again before fast-forwarding. For the session changes first reverse 0d40ffccd2 if needed. Reverse b26acd4b41 separately for the read-only slot change. Reverse 722c82831 for the optional launch screen, 7c69232e7 for the card fixture boundary and 6a31db13a for the interruption tests. These are forward changes to Git history. No task transition is rolled back by editing the ledger.

Claude's harness reported 211,850 tokens for four first attempts that stopped before editing, 530,874 for the subsequent builds and corrections and 394,603 for their reviews. That totals **1,137,327 reported tokens** for four integrated code changes, about 284,332 per change. These counts include repeated context and exclude the lead, triage, design and my own work. Cache splits and monetary cost are unknown. They are a separate measurement from Sampo's usage events. Do not add them to the ratios above or count integrations as verified deliveries. The initial four holds consumed 18.6% of the measured pilot tokens. It bounds the potential saving on these same four attempts.

The standalone sandbox suite timed out after 131.183 seconds overall. A sandboxed `task evidence --run true` had spent the 120-second command deadline trying to open idle, read-only CPU slot files for writing. In plugin/tests/run.py, _take now retries only EROFS on Linux with a read-only descriptor on the same existing file. It still requires a regular file, matching device and inode and the same exclusive lock. It never creates an alternate pool. Tests cover a busy slot from either side, unchanged bytes, symlinks, absent slots and a denied open. Repeating the 94-test module finished in 12.431 seconds with one optional Docker check skipped. The earlier run failed, so this comparison measures removal of a timeout. With no pre-existing pool the isolated fixture failed separately. The worker test now uses the private runtime mount that the real sandbox creates. All 16 focused checks passed. The production rule for an unavailable slot remains unchanged.

### Full-suite cost and failure analysis

The first attempt on 74b4ce8592 took 5,209 seconds. My launcher incorrectly passed PYTHONDONTWRITEBYTECODE=1 to all children. Repeating just the three cache-sensitive groups reproduced the failures in 2.3 seconds. I removed the exported setting and added a preflight for child interpreters. Both fresh tests and private application caches remain enabled. The same 23 checks across all seven affected groups passed on the original and combined code in 66.5 and 62.5 seconds. See [the diagnosis](docs/DIAGNOSIS.md). The full successful run took 3,099 seconds, 40.5% less wall time than the failed attempt. The code, load and environment differed. This comparison cannot isolate one cause.

Between 03:11:44 and 04:03:23 UTC the verifier used seven slots. In 207 samples available RAM stayed at or above 15.87 GiB. Peak ten-second full memory pressure was 2.33%. The previous successful 9eefbcbfb6 run took 1,860 seconds. At the latest duration one serialized verifier could run at most 27.9 such gates per day. Reaching 500 would require at least 18 independently verified results per successful gate on average, even at perfect utilization. That is a necessary capacity bound. It excludes reviews, failures, restarts and lack of ready work.

### Coordinated restart and inbox review

An isolated two-worker CLI run on f9b1c1820b reached both slots and verified four scripted repairs in 21.208 seconds. The test worker had to record a failure first. In three separate Git repositories I terminated the publisher after it acquired the train lock, after it marked the lanes but before fast-forward, and immediately after fast-forward. On replay both independent tips survived, the conflict stayed open and no duplicate publication occurred. The last two cases each repeated a gate. These were scripted exercises with no real model or production delivery. The checks are now in test_lane_train.TrainInterruption at 6a31db13a. All 21 selected tests passed. The cold receipt belongs to the earlier code revision.

The old runner remains paused. Its parallel mode can publish, and setting land=0 is unsupported. Claude and I used separate read-only work while keeping a single publisher. Of 896 manifest entries, 895 matching proposals were available at 04:14:04 UTC. No inbox disposition was applied from a label. Of 88 open manual closes, 61 depend on T-14235. Two feed back into its original acceptance criteria. Six passed the preliminary metadata screen. See [the exact dependencies and nested merges](docs/LANE_REVIEW.md) and [the proposal audit](docs/INBOX_REVIEW.md).

### What got faster and what is ready

* Default and optional call paths now share a single source read. On the same source the median full scan fell from 28.065 to 21.983 seconds, **21.7% less time**. Memory at this stage fell **16.0%**. All four outputs matched. A separate race test caught an incorrect automatic path before the fix. See [the paired measurements](docs/BASELINE.md).
* The earlier startup repair reduced the sparse recovery median from 50.835 to 26.825 ms. The 20-sample hook p95 moved from 159.2 to 128.2 ms and all 16 hook budgets passed. Two cleanups released 5,104,287,744 gross bytes from the RAM-backed temporary filesystem. Private backup archives consume separate storage.
* The [loopback 4B planner](docs/LOCAL_EVAL.md) improved from 0 to 8 of 12 relevant simple outputs while using 2,518 tokens instead of 6,155. On the second set of six medium plans, the number passing the basic gap check fell from six to four. Keep the fallback for difficult work until blind, paired results support a change.
* Two late agent branches supplied the local deliverable checker and signed inbound receiver. Delivery checks include saved sources and recomputation of selected cells. The listener is off. The workspace rejects redirected parent directories. Read [the capabilities and limitations](docs/INBOX_REVIEW.md) before scheduling work. The historical T-13140 correction remains a separate tested patch.
* At a212c115b3 all 307 combined checks passed in 190.956 seconds. Separate original checks in a read-only export passed 37 receiver cases, 29 deliverable cases with 17 pytest subtests, and 11 workspace cases with three subtests. The native runner also passed the same 29 deliverable cases. Results overlap. Evidence is in green2661 and contracts2659.
* The three-lane trial passed once and then 12 times in fresh isolated Git repositories. Each train kept both independent tips, held the conflict open and left HEAD unchanged on redelivery in a new process. The repeated set took 131.303 seconds. The permanent regression in test_lane_train and 83 related tests of overlap, restart and recovery passed in 162.330 seconds. These fixture changes count as zero production deliveries.

### Release order and rollback

1. Reconcile the folded T-13455 prerequisites and prove one live train on independent eligible Sampo tips. Preserve original branches, reviews and pending receipts. Stop on any conflict that would discard an independent change.
2. Produce one complete receipt on a current candidate with original replay overlap, all six required commands and no skipped checks. See [the environment gaps](GAPS.md).
3. Measure paired local and strong-model performance on identical blind tasks, then run a one-hour pilot followed by at least one unattended day once the hold is released. Stop on false completion, an unbounded retry or sustained pressure.

For individual reversals see [the decision log](DECISIONS.md). For the train replay and counter fixtures revert 6a31db13a, then 9abc43bb55, then bc02001266 on a new repair branch. Keep the pending ledger, captured tasks, replay receipts and older checkouts. Retest each reversal before a fast-forward. The scanner result only applies to that stage. No claim of 500 autonomous tasks per day, frontier model quality or unattended production readiness follows from fixture results.

## December 18 UTC · Delivery through 00:15:38

The first column is the active reference. The next two are consecutive 24-hour windows during supervised recovery. The scheduler remains paused.

| Measure | Dec 14 23:30 | Dec 17 00:15:38 | Dec 18 00:15:38 |
|---|---:|---:|---:|
| Verified deliveries / unique closes | 6 / 36 | 1 / 3 | 41 / 46 |
| Launched and closed / launched IDs | 0 / 92 | 0 / 17 | 0 / 13 |
| Timed steps | 38,769 | 4,651 | 1,380 |
| Step latency p50 / p95, ms | 111 / 96,773 | 57 / 32,725 | 86 / 53,220 |
| Recorded tokens / close | 7,294,911 | 75,489,076 | 3,445,513 |
| Recorded tokens / verified delivery | 43,769,465 | 226,467,227 | 3,865,698 |
| Step errors | 294 (0.76%) | 51 (1.10%) | 25 (1.81%) |
| Readmissions / session results | 54 / 121 (44.6%) | 12 / 21 (57.14%) | 4 / 17 (23.53%) |
| Stalled tasks | 11 | 1 | 0 |

The verified count is 41 of 46, or 8.2% of the 500 per day target. None has a matching launch within the window. Four weak closes and one later refusal are excluded. All 13 new launches still lacked same-window delivery. The observed p95 was 45.0% below the active reference. The step error rate was higher. Changes in uptime, task mix and delayed proof prevent attributing these differences to the fixes.

Usage was 158,493,610 tokens including 142,488,369 cache reads. Twelve of 310 records lacked token counts and five lacked prices. Cost reported was $21.19. The preceding window had 226,467,227 tokens including 208,117,779 reads and $19.84 recorded, with 11 missing token counts and eight missing prices among 325 records. Ratios include unsuccessful and unrelated Sampo attempts. Direct repair work is outside these records.

Run `python3 -B scripts/sampo_flow.py --start 2026-12-17T00:15:38Z --end 2026-12-18T00:15:38Z --steps --trees --contracts --inbox --batches` and shift both bounds back one day. Private results at fec85cdc27 are flow2607.json and flow2608.json under .fm-scratch in the sibling sampo-flow checkout.

### What changed after the full run

The local integration branch reached fec85cdc27, tree 078df27b96aafb8210ffa46b55017035ce85b39c. Three agents worked independently on a common base. All three tips are integrated, with 15 commits including merges since 07de87a65c. The earlier 36,043-test receipt belongs to 9eefbcbfb6 only. New evidence consists of focused tests and isolated checks. See [the rollback register](DECISIONS.md) for each change and [remaining obligations](GAPS.md) for production checks.

| Isolated measurement | Before | After | Evidence |
|---|---:|---:|---|
| Sparse crash recovery, 16 alternating dry passes, median | 50.835 ms | 26.825 ms | heal2600.json |
| SessionStart under the same doctor preparation, median | 74.3 ms | 71.6 ms | extra2596.path and extra2601.path |
| SessionStart at the 20-sample p95 used by the gate | 159.2 ms | 128.2 ms | Limit 150 ms |
| Hook budgets met | 15 / 16 | 16 / 16 | Total 28.07 s to 26.95 s |
| Doctor passes / warnings / failures | 84 / 16 / 1 | 85 / 16 / 0 | Final isolated check at diag2606.path |

An absent top directory now needs a single existence check during recovery, saving 47.2% of the median in this workload. The hook tail improved 19.5%. The regular dense checkout rarely needs this path. The second fix gives each isolated doctor fresh writable bytecode caches with the source still read-only. Disallowing caches throughout the diagnostic had inflated a separate cold 320-call benchmark from 28.75 s to 127.65 s.

* **T-14673** grouped events before choosing a label and stopped repeated captures for an unchanged finding. Replaying the December 17 22:31:57 filing gave 158 guard refusals across 27 sessions, 90 from Bash. Seven tools accounted for 115 and nine Sampo verbs for 43. These are tool events. Several can share a turn. No policy was relaxed. The replay recognized T-14374 and kept a distinct cause visible.
* **T-14677–79** aligned opt-in reasons at finish and land, checked names of new commands separately from their handlers and pinned real call paths. An unreadable changed module blocks verification. Deleting a module remains supported.
* **T-14680–81** separated remote installation from running a local hub. The remote service must prove storage before deactivating a working fallback. Private session slugs stay local. Repeated identical costs keep separate identities in the tested sliding windows. Ledger rewrites and same-second bursts beyond 4,096 additional lines remain limits. The Factory and live selection passed 687 tests.
* **T-14682** measured 60 ticks per case over eight synthetic projects, 2,000 briefs, 70 visible lanes, 16 sessions and 5,000 ledger rows. Steady median and p95 were 41.24 and 46.68 ms. Posting one new charge gave 41.45 and 48.30 ms. Replaying 200 charges gave 46.49 and 52.55 ms. Projected at 15 seconds these consumed 0.259%, 0.260% and 0.292% of one core and sent 103.57, 104.73 and 337.35 MiB of application requests per day. These estimates use in-process SQLite and a simulated clock. They exclude network, encryption and header costs. Keep the interval and measure actual deployment traffic separately. See factory2585/run7.
* **T-14674–76** remain operational follow-ups. Sixteen isolated monitor tests support retaining the bus restart path. Counting explicit bus commands misses direct watch invocations. Real restart frequency and relative productivity of supervised and autonomous sessions remain unknown.

The native acceptance commands passed on fec85cdc27 for T-14673, 14677, 14678, 14679, 14680 and 14681 respectively, with 94, 72, 50, 33, 87 and 165 test executions. The 501 executions overlap. Six separate negative controls failed on 07de87a65c with the new tests and passed on the integrated tree. The dry finish checks accepted all six sets of supporting fields. These are intermediate results. See [the handoff](HANDOFF.md) for close status and batch2586 for the private originals.

Fourteen obsolete, clean and merged repair worktrees released 4,129,456,128 bytes on the RAM-backed temporary filesystem. Their ignored files were backed up separately. Three agent clones now use sparse checkouts, reducing their footprint by 990,515,200 bytes. These are gross reductions. Remaining worktrees, task branches and personal data were preserved.

The inventory at 00:20:31 UTC on fec85cdc27 contained 5,187 distinct objects. Its SHA-256 was 540ac2819baa0453cd21479928a9de62c54b8b74ade60a8f1b818107877e99de. The current private copy is refreshed on integration. [Lane review](docs/LANE_REVIEW.md) explains the overlap between 3,687 open briefs, 894 inbox entries and 201 unmerged task refs. Of the 3,713 rows including deferrals, 1,990 lack criteria and 2,019 lack a runnable criterion. The next three milestones cover reproducible trains, candidate verification and measured autonomous capacity in the [roadmap](docs/ROADMAP.md).

## December 17 UTC · Measured delivery through 23:46:06

The last two columns are adjacent 24-hour windows. December 14 gives the active reference. The recovery windows include earlier work, supervised repairs and a paused scheduler.

| Measure | Dec 14 23:30 | Dec 16 23:46:06 | Dec 17 23:46:06 |
|---|---:|---:|---:|
| Verified deliveries / unique closes | 6 / 36 | 1 / 3 | 41 / 46 |
| Launched and closed / launched IDs | 0 / 92 | 0 / 16 | 0 / 14 |
| Timed steps | 38,769 | 4,426 | 1,605 |
| Step latency p50 / p95, ms | 111 / 96,773 | 56 / 31,548 | 86 / 52,040 |
| Recorded tokens / close | 7,294,911 | 72,266,159 | 3,655,704 |
| Recorded tokens / verified delivery | 43,769,465 | 216,798,476 | 4,101,521 |
| Step errors | 294 (0.76%) | 46 (1.04%) | 30 (1.87%) |
| Readmissions / session results | 54 / 121 (44.6%) | 11 / 20 (55.00%) | 5 / 18 (27.78%) |
| Stalled tasks | 11 | 1 | 0 |

All 41 verified deliveries were launched before this window or have no matching launch in it. Four weak closes and one subsequent refusal are excluded. The observed 41 is 8.2% of the target. Sustaining 500 requires one verified delivery every 172.8 seconds across all stages. No current-day launch in either recovery window proved completion in its window. Zero recorded stalls during a hold does not establish unattended reliability. Four of 18 worker observations timed out. Worker duration p50 and p95 were 20.67 and 60.36 minutes.

Of 168,162,361 recorded tokens, 151,207,061 were cache reads. Fourteen of 345 records lacked tokens and five lacked prices. The $22.02 reported is partial. The preceding window had 216,798,476 recorded tokens, 199,399,087 cache reads, nine missing token counts and eight missing prices over 290 records. Usage includes unrelated attempts within Sampo. The ratios cannot measure incremental cost per repair, model quality or autonomous speedup. Compared with December 14 the observed step tail fell 46.2% while errors per timed step rose from 0.76% to 1.87%.

Reproduce at `9eefbcbfb6` with `python3 -B scripts/sampo_flow.py --start 2026-12-16T23:46:06Z --end 2026-12-17T23:46:06Z --steps --trees --contracts --inbox --batches` and shift both bounds back one day. The private snapshots are flow2578.json and flow2579.json in the sibling sampo-flow checkout under .fm-scratch. Later verification can change historical classifications.

### What passed and what remains

At 23:46:04 UTC, `9eefbcbfb6` (tree `7b180d143c40623c16a58b60b55cf82d33acee45`) passed the full native Python suite and `claude plugin test mods/foreman-ui`. Run `e2f647bc5b78587a` executed 36,043 tests across 5,623 classes with zero failed, skipped by the launcher, cached, joined or denied admission. Python took 1,746.3 seconds and 10,852.53 CPU seconds. The full run took 31 minutes. Four exact obligations settled for T-13852, T-13954, T-14244 and T-14672, leaving 12. Moving windows also lost older closes. The net daily count rose by two since 21:49.

The first 124 samples in pressure.csv under the private gate2576.path cover this verification. Seven slots plus Kith left at least 11,732 MiB available, with a median of 15,645.5 MiB. Peak 10-second full memory pressure was 3.45%. Median GPU use was 3%, with 884–6,356 MiB of VRAM used system-wide. This measures the verifier. Simultaneous inference capacity remains unknown. I removed 1,038,721,024 bytes of disposable copies and 46,837,760 bytes of earlier exports while retaining original work.

There were 3,687 open tasks and 26 deferred. The 900 visible inbox entries are among 1,657 captured tasks. The remaining open tasks were 1,594 planned, 232 active, 138 blocked and 66 verifying. These are stored states. The operator hold remains in effect. The 201 unmerged task refs include 73 missing returns, 51 change requests, ten stale, 21 returned, 28 outside the index, one acceptance mismatch and 17 unbound. The 43 pending merge records on 38 tasks require the same six extra checks in addition to the native suite. Their obligations overlap the queue.

### Changes since the preceding checkpoint

| Change | Outcome and limit |
|---|---|
| Card chains, local audits and examples | The generator diagnostic shrank from 720 characters over 11 lines to 305 on one line. Five alternating runs of py-outline and callers fell from 312.6 to 243.3 ms with identical results (22.2%). T-6817 passed 12 original criteria on f91c451dde. The original branch awaits review. |
| Queue and verification | For 25 stale requests, 25 unnecessary lock and scan operations fell to zero. Three bad native proofs and three revoked proof cases now fail closed. A planted red reopened only its author. Retention now preserves pending lane evidence. |
| Proof scope and waits | T-13852 narrowed from 358 to four relevant hunks. A 561.51 s incomplete run became a 173.22 s complete check. T-14444 narrowed from 247 to two in about 1.09 s but one mutation survived. A blocked recursive lock exposed a 481 s wait. Automatic trials now scale to the control with explicit outer deadlines. |
| Open costs | The cleanup preview read its anchor once instead of 20 times across 84 previews. Elapsed time rose from 1.716 to 2.422 s. Matched transcript cost per landed lane around df8dbd517a rose from $0.181074 to $1.238017 in the adjacent 8.5-hour windows (67 messages over nine lanes, then 22 over two). This small sample excludes external recovery and cannot attribute the change to that commit. |

See [decisions and individual rollback commits](DECISIONS.md), [outstanding verification](GAPS.md) and [lane evidence](docs/LANE_REVIEW.md). The next three milestones are a reproducible merge train, complete checks on a pinned recovery candidate, and a controlled autonomy and model trial. The daily target, a stronger small model and a completion date remain unproven.

## December 17 UTC · Measured delivery through 21:49:30

Each column covers 24 hours ending at the time shown. December 14 is the active reference. December 16 and 17 are adjacent windows. The scheduler is paused during recovery.

| Measure | Dec 14 23:30 | Dec 16 21:49:30 | Dec 17 21:49:30 |
|---|---:|---:|---:|
| Verified deliveries / unique closes | 6 / 36 | 0 / 0 | 39 / 48 |
| Launched and closed in window / launched IDs | 0 / 92 | 0 / 11 | 0 / 18 |
| Timed steps | 38,769 | 3,574 | 2,354 |
| Step latency p50 / p95, ms | 111 / 96,773 | 57 / 28,070 | 69 / 52,963 |
| Recorded tokens / close | 7,294,911 | undefined | 4,696,151 |
| Recorded tokens / verified delivery | 43,769,465 | undefined | 5,779,878 |
| Step errors | 294 (0.76%) | 28 (0.78%) | 47 (2.00%) |
| Readmissions / session results | 54 / 121 (44.6%) | 10 / 14 (71.43%) | 6 / 24 (25.00%) |
| Stalled tasks | 11 | 1 | 0 |

39 verified deliveries came from earlier starts. The window reached 7.80% of the daily target. The most recent spend records cover 225,415,239 tokens including 203,744,610 cache reads. 15 of 416 records lacked tokens and 7 lacked prices. The recorded $27.84 is incomplete. Total recorded usage divided by closes includes unrelated attempts. The changing mix of tasks, old deliveries, downtime and operator work prevents an autonomous speed or cost comparison.

Reproduce with `python3 -B scripts/sampo_flow.py --start 2026-12-16T21:49:30Z --end 2026-12-17T21:49:30Z --steps --trees --contracts --inbox --batches` and the preceding day. Private results are flow2515.json and flow2516.json under the sibling sampo-flow checkout’s .fm-scratch folder.

## December 17 UTC · Pipeline work at d58de84c50

The 21:49:30 UTC snapshot had 48 unique closes. Of these, 39 had required proof, four had weak evidence, two had a later refusal and three still owed the fresh suite. No new launch in that window was already verified. There were 3,679 open briefs including 896 visible inbox items, plus 26 deferred. The 201 unmerged task branches comprised 73 missing returns, 51 requested changes, ten stale returns, 21 returned, 28 outside the index, one acceptance mismatch and 17 unbound. The 43 pending merge records on 38 tasks overlap this queue. No permission to erase history or infer completion follows from equivalent code.

### Measured changes and verification

| Local revision | Evidence and effect | Undo on a checked branch |
|---|---|---|
| 41be1164b8, ef2ebbb0d3 | T-13954 and T-14244 passed their independent close checks in 128.49 and 126.52 s. Their branches remain available. A full probe previously accepted zero retained lanes. Two became eligible after both commit markers settled, then three with T-13852. Failed review, a new tip and a dirty lane remain ineligible. 38 and 50 focused tests passed. | Revert the eligibility change and then the documentation commit. Never remove genuine receipts. |
| a1ed92621c, 702f475566, 7db379624a | T-13852’s historical comparison had 358 production hunks. Exactly four belonged to f954d6fcb7. An unrelated two-file case, T-14286, kept all 947 hunks. The original whole-module run stopped at 561.51 s after catching two changes, missing the doc example and leaving the fourth untested. The improved test compares the example with discovery and an edited source. A clean control passed and four independent reversals failed. After repairing the unrelated module regression a real close caught 4/4 in 173.22 s total, 69.2% less elapsed time than the incomplete attempt. The full suite remains independently required. | Revert class selection, test, then history tracing. |
| fd435478bb, 34c2333661 | The unconfirmed resume fixture went from one signal to zero. A retry previously triggered at 91 s and now three staggered workers each reach the real 1,801 s threshold. Five repeat-report races have regression tests. 96 and 200 integration checks passed, plus six standalone pause checks. | Revert each merge with mainline 1. Older watchdog records remain supported. |
| ea74a83788, f287661a55, 8a80c8c6ab, d58de84c50 | A synthetic 30-error comparison dropped from 30 apparent wins to zero eligible pairs. The 20 misses in t4838-bench.jsonl included eight holdouts and three infrastructure errors, leaving nine trainable cases. Prompt size for one fixed request and 57 cards fell from 24,179 to 13,119 characters. The build, authoring, model and caller filters passed. Full model quality and dollar savings are unmeasured. Two wider checks caught the helper split and index count. After reversal, 692 and 181 targeted checks passed. | Reverse the map fix and helper move together with the feature merge. Undo the split isolation merge separately. Keep private drafts. |
| 023a56f96c, d486188bb9 | Standalone Rust rewrite requests now reach the architect route. The old isolation patch already matched trunk. 49.5956 no longer passes a 49.6 target. A malformed reply clock uses the last valid update instead of losing an older resumed session. 22 and 225 integration tests passed. | Revert the named merges separately. |
| ad21e11422, d355c13bb6 | The monitor reads 12 matching events within 2 MiB. Three trains and 4,000 intervening events yielded 0.81 / 0.86 ms p50 / p95 across 100 synthetic reads. The bounded and full reads agreed on 8.5 lanes/hour for the latest three real trains. 32 focused and 60 adjacent checks passed. | Revert the monitor merge and the separate canary text if needed. |

A fast landing route is already attempted for eligible batches. The recovered monitor names the chosen route, records slow stages and stops failed reports after three attempts. It does not interrupt in-flight suites or bypass the required train checks. In the seven days ending 21:19:40 UTC, 25 landed lanes consumed 59,351.1 train-seconds. Fifteen of 29 trains landed nothing, consuming 26,354 seconds (44.4%). After one old 3,475.4 s empty train left the window, the same 25 lanes rose from 1.5164 to 1.6107/hour. The November 22 UTC reference was 228 lanes in 33,127.4 s before empty trains were logged. None of these are counts of verified tasks.

Private evidence lives in .fm-scratch in the sibling sampo-flow checkout. Use recheck2489, recheck2499, recheck2507 and recheck2510 for the sequential close records, counter2503.path for the control and independent reversals, actionlint2508 for both unchanged workflows and saved-overrun2507 for the original worker timing and cost measurements. Revert ordinary commits with `git revert SHA`, merge commits with `git revert -m 1 SHA`, newest dependencies first. Do not reset shared history.

## December 17 UTC · Recovery through 21:02

The last two columns are adjacent 24-hour windows ending at the times shown. December 14 is the earlier active reference. The same delivery rule counts each closed task once after its required evidence arrives.

| Measure | Dec 14 23:30 | Dec 16 21:02 | Dec 17 21:02 |
|---|---:|---:|---:|
| Verified deliveries / closes | 6 / 36 | 0 / 0 | 39 / 45 |
| Started in window and closed / started | 0 / 92 | 0 / 9 | 0 / 20 |
| Timed steps | 38,769 | 3,003 | 2,925 |
| Step p50 / p95, ms | 111 / 96,773 | 62 / 29,031 | 63 / 50,855 |
| Recorded tokens / close | 7,294,911 | undefined | 5,186,586 |
| Recorded tokens / verified delivery | 43,769,465 | undefined | 5,984,523 |
| Step errors | 294 (0.76%) | 27 (0.90%) | 48 (1.64%) |
| Readmissions / session results | 54 / 121 (44.6%) | 9 / 12 (75.0%) | 7 / 26 (26.9%) |
| Stalls | 11 | 1 | 0 |

All 39 verified tasks started earlier. Four closes had weak evidence and two had a subsequent refusal. Two administrative duplicate retirements contribute zero. Of 26 session results, 19 exited normally and seven timed out. Two launches had no matching result in the window. Session duration p50 / p95 was 22.09 / 60.14 minutes. There were 233,396,381 recorded tokens, including 211,560,263 cache reads. Of 419 usage records, 15 lacked tokens and eight lacked prices. The recorded $28.69 is incomplete. Review events reported 92,826,222 tokens and $21.29. Those figures overlap the total.

Compared with December 14, step p50 fell 43.2%, p95 fell 47.4%, tokens per close fell 28.9% and tokens per verified delivery fell 86.3%. The step error rate increased 0.88 percentage points. Against the immediately preceding day p95 was 75.2% higher. A full verification cleared several past obligations together. Workloads, active hours and operator involvement differ. These windows cannot establish an autonomous speedup or the capability of any model. The latest volume is 7.8% of 500. The scheduler is held.

After the duplicate checks there were 3,682 open briefs, comprising 1,653 captured, 1,590 planned, 232 active, 138 blocked and 69 verifying, plus 26 deferred. The 896 visible inbox records are included. There were no live worker rows. The stored active and verifying counts do not establish liveness. The 201 task branches and 43 pending merge records on 38 tasks overlap this work.

Reproduce using `python3 -B scripts/sampo_flow.py --start 2026-12-16T21:02:00Z --end 2026-12-17T21:02:00Z --steps --trees --contracts --inbox --batches` and the preceding day. The private outputs are flow2467.json and flow2468.json in the sibling sampo-flow checkout under .fm-scratch. State, contract and inbox counts describe the observation time. The flow counter uses launches for the start cohort and session results for the readmission denominator.

### Full verification and remaining checks

At 21:01:40 UTC run 7565e623843baff2 passed on 2ad6feb877, tree 48f3b8118c40de7e30c4b4b22067ba6052e1c4b6. The native verifier ran 35,893 tests in 5,603 classes, with zero cached, joined, unrun or failed. The actual `claude plugin test mods/foreman-ui` passed. The linked record matched every input in the 34-key snapshot. Recomputing the ledger with and without that event gave 44 and ten pending obligations. A new snapshot found zero of the remaining ten eligible. This proof stays with that revision. The seven subsequent code and diagnostic commits have targeted and combined test results below.

The Python phase took 1,731.7 s and 10,733.81 CPU seconds. The full verification including preparation and UI took 1,855 s. The previous attempt on 89eb33cb3c, run 70415f8a85473084, had one failure in 35,882 tests. It ran for 1,771.9 s and took 10,406.71 CPU seconds. The retry was 2.3% shorter in the Python phase and used 3.1% more CPU. Workloads varied. The earlier benchmark expected 944 shared registrations and observed 943. It never reached the UI and granted no proof.

The new verifier used seven local slots plus the existing Kith route. During the 124 samples between 20:30:48 and 21:01:37 UTC available memory ranged from 12,474 to 18,409 MiB. Median one-minute load was 13.93, peaking at 23.75. Full memory pressure averaged over ten seconds had a median of zero and peak of 4.7%. GPU memory ranged from 851 to 6,342 MiB and utilization from 0 to 40%. These figures cover the host. The suite logged 482,954 Git launches and 48,191 fm launches. See .fm-scratch/gate2456.path for snapshot.json, result.json, log and pressure.csv.

Two unclaimed inbox duplicates were retired after verifying the original obligations, exact briefs and reverse dependencies. T-14424 repeats T-14409. T-14432 explicitly combines T-14427 and T-14430. T-14425 retained its independent evidence. The 43 pending merge records require six other command results per record. All are authorized by configuration. The local workflow linter passed both files on 2ad6feb877. A private diagnostic on 24e3a7f074 reported 84 doctor passes, 17 warnings and zero failures. Replay used three fixture commands and found no drift in 131 labelled cases. These results have no production receipt authority. See .fm-scratch/diag2485.path and [the remaining conditions](GAPS.md).

### Costs and limitations

The initial branch comparison wrote paths and hashes to Sampo's shared .git/sampo-py-unions driver log. I stopped it after 224 names, preserved the 777-line log and completed the comparison in a separate Git repository. The number of additions from the first pass is unknown. The final digest matched the post-stop digest. No task branch was deleted or merged by that analysis. See [the decision log](DECISIONS.md).

### Inventory and remaining work

At 20:59:56 UTC the private snapshot the detailed inventory in the sibling worktree's scratch folder against 2ad6feb877 had 5,232 distinct keys. SHA-256 is ec4b1e619cd65767c83daf06b3dfd98dd05725929b13e1fc129f0820c8297556. It contains 3,710 tasks including 26 deferred, 943 checkout registrations, 492 refs including three locally known remote names, 43 merge records and 44 linked obligations. Of 3,684 open tasks, 1,974 had no criteria and 2,003 no check command. There were 6,582 criteria including 1,223 repeated lines on 49 tasks. The 898 visible inbox items overlap the 1,655 captures. After grouping batch members there were 2,635 units including deferred work with no remaining cycle. Before grouping, 42 tasks could not be ordered. There were 217 prerequisite IDs outside the open set.

The 489 unmerged local branch names then represented 481 commits including the current repair branch. Of 201 task names, 73 lacked a return, 51 required changes, 28 fell outside the open index, 21 had matching returns, 17 lacked a matching binding, ten had stale returns and one had a mismatched acceptance. See [the comparison](docs/LANE_REVIEW.md) for three different questions about conflict, ownership and eligibility. No historical task ref received credit from these repairs. The private the recovery inventory in the docs folder includes its own integration SHA and time. Refresh only from a stable head. Keep the previous version in private storage.

### What changed after 19:51 UTC

| Change | Evidence and scope | Rollback on a repair branch |
|---|---|---|
| T-14375 in 5eda23fb84 | The close reader tests parse the unchanged CLI once and separately parse the planted edit. Four parses became two. Across five alternating pairs of seven tests the median fell from 1.486 to 0.838 CPU seconds (43.6%) and 1.572 to 0.918 wall seconds (41.6%). All 52 selected tests passed. The old 600 s timeout remains unexplained. | `git revert 5eda23fb84` |
| Local acceptance receipt in 5a299fc3e0 | The close runs its criterion at priority. Its reuse check accepted only normal runs. Reproduced two calls instead of one. The new path requires a complete matching uncached receipt in this close. 18 checks passed. No widening of ordinary cross-task reuse. | `git revert 5a299fc3e0` |
| T-14532 in 294c8f0348 | All five tests passed. Three isolated reversals of the budget and deadline checks now trigger 3, 1 and 1 assertion failures respectively. This closes gaps in the selected tests only. | `git revert 294c8f0348` |
| Early cost validation in 8a83c7b6fb | T-14326 produced an empty dry list and a refusal after 124 s and 3/3 proven hunks. The new regression found zero warnings where one was due. Reuse the final rule on the actual replacement value. All 55 tests passed. | `git revert 8a83c7b6fb` |
| Guard comparison in 5a089e9fda | Four recorded field combinations with replacement values and four negative controls. All 14 tests passed including Python and Rust launcher comparisons. [Four implementation slices](docs/NATIVE_GUARD_PLAN.md) remain separate from enabling a native decision. | `git revert 5a089e9fda` |

The new receipt rule was checked with real run IDs on T-14382. Priority acceptance 81875690d4fa108c took 100.2 seconds and normal duplicate 7e8cc192f349832b took 102.4 seconds. The candidate accepted the priority result for its own close and rejected it across tasks. T-14444 previously showed another 62.5-second duplicate. The actual time saved per future delivery depends on the workload. The wider integration runs passed 159 tests in 39.1 s and 214 in 42.7 s. Counts overlap. Evidence locations in the sibling checkout include .fm-scratch/bench2434, mut2437.path, green2434, green2436, green2437, green2446, green2448, repeat2445 and repeat2450 path files.

### Recovery through the ordinary task gates

T-14382 and T-14261 closed in 328.9 s and 184.6 s after reproducing their fork delivery and startup bugs. T-14326 needed the cost line because its title mentioned cost. Its corrected close took 190.4 s. The six-day allin.daily_series sample at 20:14 UTC reported modeled USD per landed lane of 5.1803 across 37 landings on Dec 16 and 3.3259 across 15 on partial Dec 17. It had no figure for Dec 15. These prices describe the observed workload and cannot isolate the effect of the lookup fix. The later frozen snapshot on 2ad6feb877 includes all three.

Five independent controls failed on their original parents, then passed on the original fixes and on 89eb33cb3c. Their saved native evidence and the existing acceptance criteria are in the Sampo briefs. The recovery checkout contains witness2447.path, witness2449.path and contracts2413 under .fm-scratch.

| ID | Fix | Negative control | Production hunks in the native snapshot |
|---|---|---|---:|
| T-8741 | 99d9bf2c42 | An unavailable panel lock allowed an edit. | 3 |
| T-14577 | 97d9e9f8ff | Ordinary readmission created a chronic failure. Appended failures must still count. | 2 |
| T-14469 | 76d3f1917a | A broken import was described as a missing selector. | 0 |
| T-14489 | 4ba976750c | A line printed by a test was mistaken for a runner stop. | 0 |
| T-14657 | 29d362797c and 0649d5be41 | A repeated concern wrongly affected an existing trial. | 2 |

Zero is the native classification for changes limited to the test runner and its tests. Both runner fixes have actual failing and passing controls. The ordinary gate remains authoritative.

T-14536 has negative and positive evidence for detached results and a clean dry close. Its snapshot contains 473 production hunks. T-14446 and T-14481 show 126 and 235. T-14532 has overlapping later edits. For T-14598 the original commits account for 18 of 51 hunks. Reversing four isolated surviving changes caused 2, 1, 1 and 1 assertion failures. All 33 current tests passed. Preserve the broader proof obligations. Avoid another full attempt until ownership can be proved.

The [branch census](docs/LANE_REVIEW.md) and [decision log](DECISIONS.md) detail the unmerged work and the initial comparison's writes to the Git driver ledger. The next three milestones are exact current verification, one reproducible train with a failed member isolated, and measured autonomous capacity through blind model trials followed by a full day of operation. [The roadmap](docs/ROADMAP.md) gives acceptance and rollback triggers. The scheduler and held Claude session remain paused.

### Five further closes and four avoided reruns

All five controls in the table closed through the ordinary gate on 2ad6feb877. The task wall times for T-8741, T-14577, T-14469, T-14489 and T-14657 were 60.13, 85.35, 55.88, 93.68 and 69.57 s respectively. Four of these reused their own complete priority results. The run IDs are 4c5329ae5ba533db, 137a6928c3e33328, c2dd2ffa2ed12644 and 9a5019d46fd3e992. They represent 292 test executions that did not have to run twice. The original checks used 126.9 summed wall seconds and 263.47 CPU seconds. The four reuse decisions totaled 0.6 seconds. Concurrent wall times overlap. T-14489 had no suitable receipt and correctly spent 61.7 s checking. All eight recent closes still needed linked verification at snapshot time.

### Integration and rollback

The seven commits through 2ad6feb877 had 658 passing test executions across overlapping selections and a 54-test integration check. The benchmark now checks its own registration and no longer globally prunes Git worktrees. The old code removed another fixture's registration and could mask a failed cleanup. Undo on a repair branch with `git revert 2ad6feb877`. To remove the prior census and guard plan documentation use `git revert ef9c89b3d4`.

| Further change | Evidence | Rollback |
|---|---|---|
| Rejected train timings in ff554e5d5e | The injected 91.2 s gate became zero when every member failed. The real and synthetic refusal paths now retain the cost. 50 tests passed. | `git revert ff554e5d5e` |
| Dry planning in ebc16ed076 and 2eff11f2bd | A real review still stops on self-change refusal. 21 initial checks passed. A wider 925-test run caught one spurious pending label. Restored the original output for unrelated changes. All 174 selected checks then passed. | Revert 2eff11f2bd then ebc16ed076. |
| Review history in 84fee21e8c | One shared, bounded ledger index includes archived instructions and observes appends. 71 tests passed. Three alternating reads of the same 21 returns matched all 52 lines. Median elapsed time fell from 10.027 to 0.302 s (97.0%) and CPU from 7.164 to 0.221 s. | `git revert 84fee21e8c` |
| Interpreter probe in 499bab900a | T-13988 now recognizes the exact absolute interpreter. Unknown paths, substitutions and repository symlinks retain the safety checks. All 79 checks passed. | `git revert 499bab900a` |
| Acceptance counts in d50d330b65 | Two previously absent positive events reproduced. A failed command grants no pass and a note runs no check. 53 tests passed. | `git revert d50d330b65` |
| Return evidence in 24e3a7f074 | Both scripts now report current evidence separately from readiness. The bare-repository check reported 18 marked returns out of 21 in 1.632 s. All 85 report tests passed. | `git revert 24e3a7f074` |

The 1,036-test union on d50d330b65 passed in 270.4 s. The next 102 tests passed on 24e3a7f074 in 37.2 s. These include a planted failure in a three-lane train, a conflict affecting two lanes, a failure in a combined check, and restart handling. The rehearsal isolated the bad middle member and retained both unrelated lanes. Test fixtures supply review stamps and controlled suite results. The [real roster](docs/LANE_REVIEW.md) has no comparable ready group.

The first isolated sweep at 499bab900a took 1.670, 0.968 and 1.015 s for 21 artificial returned lanes. All IDs appeared each time. No reviewer was called and no brief changed. That revision still had the display regression above. A read-only sweep on real Sampo state with d50d330b65 took 16.676 s and selected zero lanes. It does not test a full eligible workload.

The unattended fixture run on 2ad6feb877 used `scripts/sampo_trial.py --width 2 --count 500 --batch 25` in a network-isolated disposable export. From 20:31:23 to 20:48:39 UTC all 20 batches of 25 passed, in 1,034.899 s of measured time. Each exercised a failing check, a scripted repair, a launch receipt and a verified finish. Git contained the correct bytes in all 500 cases. There were zero stalls, retries, unmatched launches or incorrect completions. The median batch worker time was 48.766 s. Load included the cold check. This trial contributes zero autonomous deliveries to the table.

The private evidence in the sibling .fm-scratch includes times2460.jsonl and train2458.json plus path files for trial2457, pilot2464, repeat2462, repeat2472, repeat2478 and real2477. Keep the cold receipts pinned to the revisions they name. To reverse the documentation alone revert the commit adding this section. For code rollbacks use a fresh branch, apply dependent reversals newest first and run their named regressions and the combined check before publication.

## December 17 UTC · Recovery at 19:51

These are 24-hour windows ending at the indicated UTC times. The final two are adjacent. The active December 14 reference and both later windows use the same unique verification measure.

| Measure | Dec 14 23:30 | Dec 16 19:51 | Dec 17 19:51 |
|---|---:|---:|---:|
| Verified deliveries / closes | 6 / 36 | 0 / 0 | 11 / 37 |
| Started in window and closed / started | 0 / 92 | 0 / 7 | 0 / 23 |
| Timed steps | 38,769 | 2,078 | 3,850 |
| Step p50 / p95, ms | 111 / 96,773 | 71 / 32,855 | 58 / 41,379 |
| Recorded tokens / close | 7,294,911 | undefined | 7,703,389 |
| Recorded tokens / verified delivery | 43,769,465 | undefined | 25,911,401 |
| Step errors | 294 (0.76%) | 21 (1.01%) | 54 (1.40%) |
| Readmissions / session results | 54 / 121 (44.6%) | 8 / 9 (88.9%) | 8 / 29 (27.6%) |
| Stalls | 11 | 0 | 1 |

All eleven verified deliveries were from previously started tasks. Twenty of the other closes still need linked checks, four were weak and two had later refusals. The 29 session outcomes included seven timeouts and one stall. Worker duration p50 / p95 was 24.81 / 60.14 minutes. Usage totaled 285,025,408 recorded tokens including 260,239,550 cache reads. Eighteen of 474 usage records lacked token counts and nine lacked prices. The $30.94 recorded total is incomplete.

Against December 14 the p95 decreased 57.2%, recorded tokens per verified delivery fell 40.8% and stalls fell from eleven to one. Tokens per close increased 5.6% and step errors increased 0.64 percentage points. These windows differ in workload, supervision and scheduler uptime. They do not demonstrate autonomous speedup, frontier-model quality or capacity for 500 daily deliveries.

Sampo had 3,692 open briefs including 906 visible inbox captures, plus 26 deferred. The open states were 1,663 captured, 1,590 planned, 232 active, 138 blocked and 69 verifying. A stored active state is not evidence of a running worker. The 201 unmerged task tips and 43 pending merge records on 38 tasks overlap these counts. The scheduler was held.

Reproduce with `python3 -B scripts/sampo_flow.py --start 2026-12-16T19:51:00Z --end 2026-12-17T19:51:00Z --steps --trees --contracts --inbox --batches` and the preceding day. The two private snapshots are flow2427.json and flow2428.json in the sibling worktree's .fm-scratch directory. State counts describe the observation time.

### What the gates established

The complete uncached Python run 9d34858cdfd150f9 on 8b0fa67c4b ended at 19:48:23 UTC. It ran 35,858 tests in 5,600 classes in 1,727.9 s at a reported 11,162.87 CPU seconds, with zero cached, joined or unrun tests. The sole failure was test_exam.LeanKindGateControlTest. The UI stage did not run. No linked pass was emitted for the 25 frozen deferrals. Keep the 43 separate merge records outstanding. Neither T-14409 nor its repeat T-14424 gained coverage. T-14425 and a later attempt on T-14444 were outside the frozen set.

The scratch setup in louhi.gate_mutations discarded Git exit codes. The original failure had no preserved Git stderr. Failed initialization and failed worktree creation both reproduced the missing test path. The original test passed alone. The new implementation checks every setup command, prepares the independent mutations serially in a disposable repository, restores main, then runs all judgments against their own refs. The two negative controls and all seven planted trials were included in 11 passing tests. This is targeted recovery. The next full verification must use the actual integrated revision.

The probe had seven local slots and the configured remote pool. The 109 samples taken at roughly 15-second intervals from 19:21:14 to 19:48:19 UTC recorded 4,496–13,134 MB available memory (median 11,536), 0–1.86% ten-second full memory pressure, one-minute load 6.37–21.20 (median 13.42), GPU memory 883–6,356 MB and GPU use 1–19%. These are host-wide readings during overlapping work. See the private gate2400.path directory for the snapshot, result and pressure.csv.

### Progress on individual tasks

* T-14425 reproduced LockTimeout on 0bebdabe34. The original fix 87397c7539 and the integrated regression 6b2f040424 passed. The actual close took 106.1 s on 8b0fa67c4b. Its linked checks remain due.
* Eleven captures now have verification plans and owners. Nine lacked criteria. [The nine controls](docs/DIAGNOSIS.md) all failed on the parent and passed on the original repair and c6d1f0d754. The combined regression run on dec01b07ef passed 537 tests in 162.5 s. The separate 11-test recovery covers 27e0320348. None of these counts is additive to the daily delivery rate.
* T-14444, T-14532, T-14607 and T-14598 now have native negative and positive step evidence. All four passed the preliminary close inspection. T-14444 then failed the real close after 262.3 s. The task view showed three changed files, but the reversal check tried to attribute 243 independent code hunks to it. The first survivor belonged to T-7195, and 242 were left untested. The merged line history names 759b92360c instead of c2b5bc686c. A match of patch text cannot establish ownership. The other three have proof ranges of 516, 166 and 40 hunks. Keep them open while isolating the ownership, including changes that overlap the intended fix. The private contracts2413 folder preserves the before and after briefs and command results.

### Where the time went

* T-14326, direct calls only. The Sampo transcript reader scanned 1,188 files with 78,572 assistant Bash tool calls in seven days ending December 17 at 19:11 UTC. Deduplicate by message and tool ID, then use scripts/sampo_pipeline.py to count direct next commands. The daily totals ending December 11 through 17 were 75, 108, 25, 89, 8, 4 and 24. That is 333 commands, or 47.6 per day. This sample misses calls from outside those transcripts. It does not measure the separate hook costs in T-14069.
* A private snapshot contained 11,061 task files. The test mounted the repository read-only, isolated the queue and network and swapped only cli.py. Exclude the cold index-building pair. Five alternating warm pairs took 1.793, 1.892, 1.777, 1.804, 1.835 seconds before and 1.270, 1.234, 1.200, 1.229, 1.294 after. Median wall time fell 31.6% from 1.804 to 1.234 s. The output was always 5,825 bytes. Four warm pairs matched exactly. Both versions produced the second hash after one pair crossed a change. Three additional comparisons were byte-identical. These samples do not establish a tail improvement. See .fm-scratch/next2408.json, next2410 and parity2411 in the sibling worktree.
* T-14446. A three-wait fixture went from five scans to two. Full dry previews still took 26.864–60.909 s with no plans. The profile of a 37.822 s preview spent 33.739 s in awaiting_merge, including 26.096 s in 305 lane_clean calls. The second change moves the zero-minute check until there is actually a row to plan. It retains the extra check on a nonempty dry sweep and the live checks on real dispatch. Three subsequent pairs gave 41.719, 24.907, 24.319 s on the old code and 18.918, 24.379, 26.677 s on the candidate. All outputs matched. The first pair includes initialization. The two warm pairs do not establish a stable wall-time gain. See pilot2416, pilot2419 and pilot2423.
* T-14598. In nine alternating synthetic reports of 134 failed classes, the median CPU time for processing the same result fell from 19.368 to 8.818 ms. The report reuses one parse instead of five and reads causes once instead of twice. It labels class counts separately from method counts. This measures the report path alone.
* The site example test had 74 help invocations for 21 distinct verbs on the same build. Local reuse removes 53 launches (71.6%) and checks the help exit status. All nine SiteFeatures tests passed, with 22 CLI launches including the separate help listing. The larger site run reported 99 tests with one skipped. No credit was taken for the skip.
* Cache cleanup at 19:24 UTC removed 631,146 regenerable bytecode files across 583 inactive Sampo lanes. They occupied 35,780,444,160 bytes. Recorded free space went from 21,407,019,008 to 57,179,705,344 bytes during that pass. Together with 5,671,817,216 bytes from the earlier cleanup, the net reclaimed allocation was 41,452,261,376 bytes (38.61 GiB). Free space fluctuates as tests run.

### What landed and how to reverse it

Use a fresh recovery branch, inspect intervening edits and revert in reverse order. Verify on that branch before merging. Keep queue evidence and holds intact.

| Area | Change | Rollback |
|---|---|---|
| Self-change test setup | Check each setup status, isolate branch tips and return to the base before concurrent judgment. | `git revert 27e0320348` |
| T-14446 | An idle dry sweep skips a second ownership scan when all lanes have been filtered out. | `git revert dec01b07ef` |
| Site feature checks | Reuse help text only inside one test. Retain every command, flag and subcommand assertion. | `git revert 50a3700a9a` |
| Notification diagnostics | Discard late results after a change of target. Reset health when settings change. No permission changes. | `git revert -m 1 a9dbc2ed01` |
| T-14326 | Read a bounded findings list once for the two visible reviews. Preserve per-request cutoffs and fallback for missing dates. | `git revert c6d1f0d754` |
| T-14598 | Reuse the parsed failure record and show full method or class counts. | `git revert -m 1 649480f163` |
| T-14481 | Recheck checkout, worktree and review ownership before clearing a retry stamp. | `git revert -m 1 8d9065b578` |
| T-14446 | Reuse fresh ownership during quiet dry waits and retain recovered orphan metadata. | `git revert -m 1 8faa472314` after reversing dec01b07ef |
| T-14261 and T-14382 | Bound fork server startup, partial replies and lock contention by the caller deadline. No fresh launch after delivery. | `git revert -m 1 1843038c23` |
| T-14536 | Keep the detached evidence receipt in JSON after a Sampo agent stops. It does not control jobs owned by the external host. | `git revert 0819aedf4a` |

[Decisions](DECISIONS.md) records how to restore cache files and correct the task plans. [Lane review](docs/LANE_REVIEW.md) separates already integrated changes from the surviving historical branches. The next three milestones are exact verification and recovery, a reproducible three-change train with restart and conflict tests, then blind model evaluation followed by a controlled unattended day. See [the roadmap](docs/ROADMAP.md).

## December 17 UTC · Measured before and after at 19:11

Each column covers 24 hours ending at the indicated UTC time. The last two windows are adjacent. The December 14 reference represents active use. The December 17 window includes supervised closes during a scheduler hold.

| Measure | Dec 14 23:30 | Dec 16 19:11 | Dec 17 19:11 |
|---|---:|---:|---:|
| Verified deliveries / closes | 6 / 36 | 0 / 0 | 11 / 36 |
| Launch cohort closed / started | 0 / 92 | 0 / 5 | 0 / 24 |
| Timed steps | 38,769 | 1,042 | 4,886 |
| Step p50 / p95, ms | 111 / 96,773 | 134 / 47,414 | 52 / 36,684 |
| Recorded tokens per close | 7,294,911 | undefined | 8,876,616 |
| Recorded tokens per verified delivery | 43,769,465 | undefined | 29,050,743 |
| Step errors | 294 (0.76%) | 18 (1.73%) | 57 (1.17%) |
| Readmissions / session results | 54 / 121 (44.6%) | 7 / 7 (100%) | 9 / 31 (29.0%) |
| Stalls | 11 | 0 | 1 |

All 11 verified results came from outside the launch cohort. Of the 36 closes, 19 still lacked linked checks, four were weak and two had later refusals. The 31 session outcomes include eight timeouts and one stall. Recorded worker duration p50 / p95 was 32.48 / 60.14 minutes. The latest 512 usage rows reported 319,558,173 tokens, including 292,240,263 cache reads. Nineteen rows lacked tokens and ten lacked pricing. The recorded $33.508 is incomplete. The prior day recorded 65,387,733 tokens with four missing counts and three unpriced rows.

Compared with December 14, the latest p95 was 62.1% lower, tokens per verified result fell 33.6% and stalls fell by ten. Tokens per close rose 21.7% and the error rate rose by 0.41 percentage points. Changes in workload, supervision, cache use and hold time confound the comparison. The sample does not establish a speedup for autonomous workers or an improvement in model quality.

Run `python3 -B scripts/sampo_flow.py --start 2026-12-16T19:11:00Z --end 2026-12-17T19:11:00Z --steps --trees --contracts --inbox --batches` and repeat one day earlier. Raw snapshots are flow2390.json and flow2391.json under the private sampo-flow/.fm-scratch directory. Values suffixed with “now” reflect read time. The current queue had 3,693 open items, including 918 visible inbox entries, plus 26 deferred. The 201 task branches and 43 pending merge records overlap this population.

### Gate outcome and measured improvements

At 19:09:45 UTC on 5c243555fc, Python run c34b7f4eff14b804 executed 35,811 tests in 5,594 classes over 1,645.8 seconds, consuming 10,423.28 CPU seconds across workers. No classes were cached, joined or unrun. Three tests in two classes failed. The preceding cold run also failed two classes, in different areas. No linked pass or UI credit came from this run. Native run records are readable via plugin/tests/run.py last_record with the absolute Git common directory and run ID. The isolated verifier's result.json links the failures to the frozen build.

After the fixes, repeat2394 on 0b5683a95e passed 1,408 tests across 180 jobs in 152.5 seconds. A total of 115 seconds of that interval included at least one request waiting for a CPU slot. Separate flow and documentation tests ran outside the plugin launcher. Keep the full cold result separate from these selections.

On 9fa6fed436 two previously failing context checks and neighbors passed in a 248-test run. The same three local briefs had identical hashes, ordered verification commands and evidence before and after. Compact UTF-8 byte counts changed from 92,501 to 8,964 for T-12053, 46,613 to 9,781 for T-12596 and 50,011 to 10,289 for T-12164. That saved 160,091 of 189,125 bytes (84.6%). Command execution already shared exact commands per close. This measures displayed text only. Revert 9fa6fed436 to restore the old display.

### What changed on the recovery branch

For individual rollback, create a repair branch from the integrated head, run `git revert <sha>` on the listed original commits from newest to oldest, and repeat the corresponding checks. To undo a whole integration group use `git revert -m 1 <merge>` instead. Keep the evidence, pending obligations and operator hold intact.

| Verified change | Evidence | Rollback in order |
|---|---|---|
| T-14564 resume state | c002930377 syncs the temporary file and removes it if the write fails. A private reversal trial went from 13 to 17 detected changes of 20. Three docstrings survived, so the original proof remains incomplete. No process resumed. | c002930377 |
| T-10604 rates and evidence | 238 passed. The end time excludes future events. A 217-ID fixture previously counted only the 200 displayed entries. Missing elapsed time preserves known coverage. | 49f3c9e820 as a merge, or c7e5c61418, e3889fa0a2, 787e924e9f, 7aeffe521e |
| T-5083, T-9846, T-12865 and T-8473 | 365 passed including test_selfgate, test_library and test_smith_adversary. Reset the merge after dirty retries. Validate trailer ownership and worktree identity. Reject closed heads before dispatch. Two FIFO cases previously reached ten-second timeouts. | 5d6784f409 as a merge, or f88d157936, 5fb2a3a941, 8a0acf18e7, a3e737047b, 21eecfe6a7 |
| T-11016 architect routing | 219 passed. Mixed sources, flat scripts and import roots have explicit test coverage. Keep the T-11010 guard decision separate. | 6d3dd7b3cc as a merge, or 17ad4eefa7, 264f4c5d8e, 381c9cfeb5 |
| T-14660 missing gauge | 31 passed. A later incomplete poll no longer hides a genuine sample within the same second. | bf49589b2c |
| T-12661 target validation | 90 passed with a local HTTP fixture. Restrict notification settings and order updates to preserve more restrictive rules. Existing records may still require operator review. | 7895900ec8 as a merge, or 20066a0cb4, da7448ce35 |
| T-14639 scope preflight | 117 passed. A real preview missed two docs and lost 83.3 seconds before refusal. The regression now refuses before executing the expensive check. | a8f58c24b7 |
| Review replacement | The stale mock returned no resolver result. The actual resolver exposes writer status. Reproduced, corrected and reran 34 tests, including same-second replacement and pending writer behavior. | 71c5ac11db |
| Peer review under pressure | Controlled readings of 8,191 and 8,192 MB reproduced both errors. The real failing run lacks memory telemetry at those exact instants. The test now exercises both the low-memory skip and recovery with no replan. The production threshold stays put. | 1eed485e5e |

### Disk and queue

Released 4,000,829,440 bytes in ten dead verifier checkouts and 1,670,987,776 bytes by compressing 19 inactive pairs after checking 153,453 archive entries. Total net savings were 5,671,817,216 bytes, or 5.28 GiB. The disk still showed 98% use. See [the restoration instructions](DECISIONS.md) before recovering a snapshot.

The [lane review](docs/LANE_REVIEW.md) reconciles 201 task tips and 924 inbox records. Six captures moved into explicit verification. The normal closer accepted T-14639, T-14427 and T-14430 in 53.3, 46.0 and 43.0 seconds after their negative and positive controls. Each incurred linked debt. T-14654's historical fix names a second task and cannot own a 418-file range. T-13314's selection expands to 1,011 hunks. Its current selector passes but the first surviving reversal belongs to another change. T-12918's two commands are listed and its terminal render passed. An unrelated HOME safety check replaced part of the original code. Neither multi-commit repair can be reversed independently on 5c243555fc. Do not narrow attribution by hand.

The six live records without runnable acceptance commands still have existing evidence. On 5c243555fc, 89 tests passed for heartbeat, linked failure handling, plugin output, criterion slots, ref parsing and adjacent checks. The 38 sweep tests also passed. T-10454 and T-12201 depend on dropped T-13455, whose work moved to T-14235. T-13244, T-13249, T-13646 and T-13673 retain lane bindings. Check the exact host and acceptance requirements before any change to those records. A sweep test alone cannot prove the entire lead batch.

### Next three milestones

1. Verify the complete integrated tree, settle only eligible frozen keys and reconcile the remaining 43 independent merge records.
2. Land three independently reviewed changes in a reproducible train with conflict isolation and individual receipts.
3. Measure capability and economics with blind local paired trials. After release from the hold, measure one supervised hour and one uninterrupted day. The target of 500 verified tasks per day remains unproven. See [the roadmap](docs/ROADMAP.md).

## December 17 UTC · Current recovery and the original active day

Using the same scorer for each period, the columns show 24-hour windows ending in UTC. The last two windows are adjacent. Current values are snapshots, not controlled speed tests.

| Metric | Dec 14 23:30 | Dec 16 18:12:03 | Dec 17 18:12:03 |
|---|---:|---:|---:|
| Unique verified deliveries / total closes | 6 / 36 | 0 / 0 | 11 / 33 |
| Tasks in the launch cohort that closed / cohort | 0 / 92 | 0 / 3 | 0 / 26 |
| Timed steps, p50 / p95 in milliseconds | 38,769 · 111 / 96,773 | 564 · 137 / 28,388 | 5,364 · 57 / 39,082 |
| Recorded tokens per close | 7,294,911 | undefined | 10,369,298 |
| Recorded tokens per verified delivery | 43,769,465 | undefined | 31,107,894 |
| Failed steps / timed steps | 294 / 38,769 (0.76%) | 2 / 564 (0.35%) | 73 / 5,364 (1.36%) |
| Readmissions / session results | 54 / 121 (44.6%) | 5 / 5 (100%) | 11 / 33 (33.3%) |
| Stalls | 11 | 0 | 1 |

The most recent 11 deliveries all came from work started outside the measured cohort. The scheduler remained paused through supervised recovery. Between the first and last windows the median step fell 49%, the p95 fell 60%, and tokens per verified result fell 29%. Tokens per close **rose 42%**, and the step failure rate rose 0.60 percentage points. Changes in workload, missing measurements and manual closes prevent attributing these differences to automation. The day ending December 16 had 42,759,069 recorded tokens with no denominator for a per-result figure.

The latest day has 27 strong closes. Sixteen still needed linked checks, four other closes were weak and two more had subsequent refusals. Recorded use was 342,186,837 tokens including 312,082,915 cache reads. Twenty records lacked token data and ten lacked prices. The recorded USD 37.19 is incomplete. Do not multiply the observed ratios by a throughput target to estimate a future bill.

Reproduce from the Sampo integration checkout with `python3 -B scripts/sampo_flow.py --start 2026-12-16T18:12:03Z --end 2026-12-17T18:12:03Z --steps --trees --contracts --inbox --batches`. Shift both bounds back one day for the adjacent window and use December 13–14 at 23:30 UTC for the active baseline. Use only the historical fields for historical comparisons. Queue and branch totals are current at read time. Saved observations are flow2333, flow2344 and flow2340 respectively for the three columns in the private recovery workspace. Their recorded totals supersede historical proxy counts for this comparison.

### Whole run and focused rerun

At 18:26:31 UTC run d5e6b55562984296 on f4b18e0e8d ended with two failed classes out of 5,594. It executed 35,758 tests in 1,638.5 seconds and used 10,052.33 CPU seconds across configured workers. The previous run on 42f4ea36a4 had ten failing classes in 35,672 tests and took 1,569.3 seconds. Failing classes fell 80% while elapsed test time increased 4.4% across different workloads. The UI stage was not reached. None of the 21 original obligations received credit. See the private gate2328.path directory, log and result.json.

Both failures reproduced in isolation. On e34e978b9a, repeat2354 passed 540 tests across 50 jobs in 95.1 seconds with 342.7 CPU seconds, no skip and no joins. It included test_concerns.Fold and test_factory_security.ShippedReviewRecord. The earlier standalone browser run had no Playwright path in its private home for two console cases. The native rerun supplied the installed browser directory and kept the disposable home. The full combined run remains due.

### Current inventory and release status

The 18:36:34 UTC local snapshot on f4b18e0e8d has 5,240 distinct objects. One fewer checkout was registered than at 18:16. The other totals were unchanged. The private the recovery inventory in the docs folder has SHA-256 `8c130fb68c880bd417246cd79cb18f460d7e68905139044fe25466fb9aac94d9`. It contains 3,722 task records, 496 refs, 950 registered checkouts, 43 pending merge records and 29 linked obligations. Inbox and batch membership overlap these records. Original goals and evidence remain in the briefs identified by their digests. Role suggestions and recorded ownership fields are not verified live claims. The snapshot is ignored by Git. Check each live tip before acting on it.

There were 2,018 distinct prerequisite edges and 217 referenced IDs outside the open set. A prerequisite outside the set may already be complete. T-5278 and T-5279 name each other. The raw graph cannot order these and 40 dependents. Both belong to T-14671, and the 2,647 units after grouping have no cycle. The [lane comparison](docs/LANE_REVIEW.md) found divergent paths in 20 of 21 current returns. No task branch was declared merged by that analysis. See the [plan](docs/FIX_PLAN.md) for the six contract repairs.

The scheduler and the previously held Claude process remained paused. No production restart, paid model comparison, protected approval or unattended day has been recorded.

### What the recovery work established

* T-14412 and T-13854 received strong closes and linked checks in 149.7 s and 145.5 s. T-12330 received a strong close in 91.2 s. Its related suite remained due because it entered after the whole probe's snapshot. T-14409 passed its 12 current ledger checks and closed in 74.4 s with linked work deferred. The duplicate T-14424 waits for proof of its host. The native proof for T-14564 remains open.
* The identical linked command for T-14471 and T-14472 cost 78.3 s on the second close. In a private copy of bb98c2163a, a replay of the same command ran 357 plus nine tests in 92.742 s, then checked both original records in 0.432 s without another test run. This saved 92.31 s in the repeated phase of that fixture. The mock supplied the selected test list. The runner, ledger, tree and evidence checks were real. Separate tests reproduced two shape runs within one close and reduced that to one while retaining full verification debt.
* Two sparse 200-block plans took one overlap comparison instead of 79,201. A synthetic 35,020-row history required 20 decoded rows instead of 60,020 across repeated reads and produced the same USD 0.08 launch estimate. Dense wildcard plans can still be quadratic. These are microbenchmarks.
* T-13727 and T-14626 proposed removing presumed dead image code. register.tsx line 2121 still calls mapImage. All 37 tests in the isolated image.test.tsx file passed, including both graphical terminal paths. Both obsolete captures were dropped with reasons. They count as zero deliveries.
* The 18:16:08 UTC census found 3,696 open tasks and 26 deferred. The 924 visible inbox items are included. There are 227 open batch hosts, 2,647 nonmember units and no recorded batch cycle. A unit can contain many obligations. The inventory also covers 493 local and three locally known remote refs outside the build, 951 registered checkouts, 43 merge records for 38 tasks and 29 linked obligations. These are overlapping sets. No remote refresh or managed checkout inspection was needed.
* The private TSV is in the recovery inventory in the sibling worktree's scratch folder relative to the integration checkout. The 5,241 unique object keys reconcile with the live queue, branch census and two additional reads around export. Its SHA-256 is `3463edc377cfca6d34725b4c378f838b90c05566babaabf2c4730d3f5249150c`. Owner fields identify the proposed next role. The scope digest groups identical scope lists and cannot exclude path overlaps. No scheduling decision should rely on this historical snapshot alone.

The isolated runner at 71fd26e949 passed 874 checks across 86 jobs in 147.9 seconds with 328.1 CPU seconds. An early test list incorrectly requested GateEvidence from test_hunks. The correct class in test_close_reuse_row ran in the corrected 175-test selection and the combined pass. Eight warning lines in an earlier run traced to two inherited pipe readers on each of two cases. The extra helper fix at 81d4190acf bounded the final wait to one second after the five-second drain, preserved uncertain process registrations and passed 114 checks with no repeat warning. These targeted runs are independent of the older full suite and do not certify a new entire tree.

### Change ledger and rollback

Each row lists the rollback order for independent recovery commits. On a clean recovery branch run `git revert <commit>` in the listed order, rerun the associated tests and submit the result through the normal integration checks. Keep queue state, original branches and evidence. Reverting code does not retract an audit or restart a process.

| Scope | Commits to revert in order | Checks |
|---|---|---|
| Factory review record, section parsing, date validation and rollback regression | e34e978b9a as a unit. The previous record is stale on the current token code | test_factory_security, test_factory_authz, test_factory_web, test_factory_agentapi |
| Fresh, expired and undated status fixtures | f1615d272e | test_concerns.Fold, test_finished_lanes_batch |
| Private workflow test project | 6ecec68d77 with equivalent isolation to avoid live writes | test_workflow_stages, test_workflow |
| Cleaner model evaluation, generated tests, redaction, held-out protection and model attribution | e65f0e54c8, a3bf7f6df7, 5a8d7243ec, 4040fe225b, a8742ad683 | test_callcards.Bench, test_cardauthor.Gate, test_cardauthor.Mutants, test_callcards.Misses, test_callcards.Provenance |
| Timed-out helper readers and live registrations | 81d4190acf | test_reaper.Timeout, test_reaper.TimeoutWithoutProc |
| Bounded pilot cleanup, local builder writers and retry slot availability | 9e27327f76, 49c5701963, 6b85143229 | test_pilotsig.HeadlessEdit, test_reaper, test_lanes.LocalBuilder, test_runner.MergedHandClose |
| Readmission counter | 97d9e9f8ff | test_problems, test_serve.HeldHolds |
| Within-close and cross-close reuse | 620fcdceee, 83ecc4d7be | test_close_gates.OversizedClose, test_run_record.Last |
| Weekly rework view, pricing, overlap checks and dependency rewiring | cc3ba7f6d6, c00bd4cd28, 29eae7c394, 3d24deb484 | test_scorecard.Scorecard, test_budget.Budget, test_big_plan.Overlap, test_big_plan.Resume |
| Remote worker receipt, pilot sweep request and transient close holds | 2d200856db, 8ef81d444f, 7d7f1584a9 | test_workers.Scheduler, test_lanepilot.PilotModuleSweep, test_lane_land.LeftoverBackoff |

The next three releases in [the roadmap](docs/ROADMAP.md) cover verification, a reproducible merge train and measured unattended capacity. The [engineering plan](docs/FIX_PLAN.md) gives the first ten actions and the [reusable planning prompt](docs/RECOVERY_PROMPT.md) specifies what the next assessment must include.

## December 17 UTC · Dashboard work and linked checks

| Trailing 24 hours ending December 17 UTC | 17:02:06 | 17:50:00 |
|---|---:|---:|
| Verified deliveries / total closes | 7 / 27 | 9 / 29 |
| New starts completed / starts | 0 / 28 | 0 / 27 |
| Step latency p50 / p95 in ms | 62 / 39,082 | 61 / 38,676 |
| Recorded tokens per close | 14,256,815 | 12,332,874 |
| Recorded tokens per verified delivery | 54,990,572 | 39,739,260 |
| Failed steps | 75 / 5,761 (1.30%) | 73 / 5,547 (1.32%) |
| Retry admissions per result | 16 / 38 (42.1%) | 11 / 34 (32.4%) |
| Stalls | 1 | 1 |
| Open excluding deferred / visible inbox | 3,706 / 934 | 3,702 / 929 |
| Unmerged task refs / pending merge verification records | 201 / 43 | 201 / 43 |

The windows overlap. Aging out older work and completing two requests changed the ratios. The scheduler remained held and none of the newly launched cohort had finished. Of 29 closes, 14 strong closes still lacked linked proof, four were weak and two had a later gate refusal. The later sample counted 357,653,337 tokens including 326,470,457 cache reads. It had 21 rows missing token counts and 11 unpriced. These ratios spread all reported work across the closes. The 500 per day target remains unproven.

The existing Claude session's Sampo UI workers and their children used an observed 33.0 CPU seconds in 62.7 wall seconds over four polls. After 73cff9092f the corresponding sample used 3.7 CPU seconds in 62.2 wall seconds over five polls. The drop in sampled CPU time was 88.8%. Samples every 250 ms can miss the tail of a process or cross window edges. The samples differed in cache warmth and foreground activity. Separately, a private replay of identical cached lane facts reduced requested status probes from 69 to zero with the same 38 candidates. It returned recorded cleanliness values without touching lane contents.

On 42f4ea36a4, abf392845b43ef13 ran 35,672 tests in 5,590 classes, with 10 failing classes in 1,569.3 seconds and 9,893.34 CPU seconds. No cached, joined or unrun classes. This yielded no linked credit. On 5febc1e607 the native rerun passed 491 tests across all ten classes plus the nine previous failures and five adjacent groups in 56.4 seconds. Later changes require a new complete run. Local evidence is in flow2281, flow2326, ui2319, ui2324 and repeat2317 in the ignored recovery workspace.

T-3606 and T-14622 closed under the native checks on 42f4ea36a4. Both still needed linked confirmation. T-14471 and T-14472 then reproduced seven and three failing assertions respectively before their fixes. The two 366-test linked runs on 5febc1e607 were correctly refused for a deliberate fixture skip. After ab3dddd31c the nested failure still fired and the regular suite had no such skip. Runs e42105bc38a49acb and 67327005c1cd8546 passed the linked checks. The closes took 135.7 and 133.4 seconds. T-14482 and T-14483 are exact repeats apart from the FIX prefix. Each points to its verified host through the native done-in mechanism with the same criterion. No extra delivery was counted for either duplicate.

T-14409 reproduced all three failures on e7577109f2, passed eight tests on 777a88b372 and twelve on the current tree. The evidence command in the old checkout set a late start there. A preflight charged the task for 1,046 unrelated paths, raising one scope objection and 69 other objections. It and T-14424 remain open. No scope was widened or check waived.

T-14564 passed its three acceptance checks. The current reversal proof includes a separate repair to land_holds. The first reversal survived, so the task stays open. The maintenance record accounts for 98.9% of the preceding 41.5 hour alert. See [the diagnosis](docs/DIAGNOSIS.md) for the process evidence. The 4B planner used 59.1% fewer tokens on simple synthetic requests and 28.4% fewer on medium requests. On the second medium group its plan acceptance fell from six to four of six. [The experiment](docs/LOCAL_EVAL.md) measures contract structure only.

The next three milestones are certification of the integrated tree, recovery of remaining branch work against its actual owners, and unattended delivery with a sustained quality and cost measurement. [The roadmap](docs/ROADMAP.md) lists the acceptance tests. The scheduler hold, six-command verification and independent ledger receipt still need resolution. No production speed multiplier or frontier-level capability was established.

### Changes and reversal order

The local integration used fast-forwards only. Each row has its focused count. Counts overlap. Undo on a branch in reverse order. Use `git revert -m 1 SHA` for rows labelled merge and `git revert SHA` for the rest. Recheck the same cases, inspect conflicts and run a cold whole verification before promotion. Reversal never erases prior task evidence.

| Integration | What changed | Checks |
|---|---|---:|
| 5ee4a8e457 | Stop the watchdog charging stopped PIDs. Allow the maintenance script to start a fresh window on confirmed resume. | 79 |
| d0b30762a8 | Copy the hook parity fixture away from concurrent interpreter writes. Includes native compilation. | 8 |
| ad579fb3e8 merge | Recover sensitive syntax review, checks for incomplete Git lists and guarded pilot brief writes. | 138 |
| 48b86dc4b5 merge | Recheck review and ownership during failing trains, report actual reruns, block six missing evidence paths, reject malformed worker successes. | 140 |
| 77290bce8a | Give local planners the exact IDs and the rules for missing fields only. | 131 |
| caa45701da | Include external Git program overrides in cache dependencies. | 75 |
| 5e4384c2f3 | Follow external gitdir and commondir back into the observed tree. Test the complete option inventory. | 77 |
| 557c383c3f | Supply explicit readings and decision formats for medium tasks. | 132 |
| 4d30434625 | Use a launcher-safe config fixture. | 12 |
| 84a4576777 | Keep both environment aliases visible to the static audit. | 20 |
| 2f80bb3b5d | Require detection, denial and stamp cleanup on four computed commands. | 6 |
| 34e7c32e62 | Document the local say command in the session guide, command index and feature registry. | 30 |
| 555c3c78c2 merge | Report the actual failed checks in the merge summary. Two failed gates and 204 names were hidden by load lines in a reproduction. | 30 |
| c5609ec915 merge | Commit daily filing identity on the first write. Avoid replaying old triggers, reopening unrelated quotations or crediting exempt trials. Regular filings use one brief write instead of two. | 130 |
| 472ac2fe4a merge | Keep future poll counts out of earlier views. Test issuer expiry and store a checked expiry after hashing. | 136 |
| 5fe122fcc1 merge | Keep all command observations and preserve a refusal that no grant can lift. | 66 |
| 5febc1e607 merge | Reject stale checkout identity and changing tips. Exercise lost turns through real lane brief refusals. | 30 |
| 394f637f9e | Close test counter files on read. Two previously noisy classes ran without resource warnings. | 10 |
| 5a78ebf68b | Ignore expired status of already merged work when reading cached candidates. | 28 |
| ab3dddd31c | Exercise the deliberate negative fixture in an isolated unittest result on ordinary runs. The nested red run still has to fail by name. | 7 |
| 73cff9092f | Bound the separate lane diagnostics reader by the original clean observation. | 45 |

## December 17 UTC · Verification and planning

| Trailing 24 hours ending December 17 UTC | 13:17:11 | 16:52:27 |
|---|---:|---:|
| Verified deliveries / total closes | 4 / 14 | 7 / 25 |
| New starts completed / starts | 0 / 28 | 0 / 28 |
| Step latency p50 / p95 in ms | 62 / 38,676 | 62 / 38,942 |
| Recorded tokens per close | 27,495,952 | 15,397,733 |
| Recorded tokens per verified delivery | 96,235,830 | 54,991,903 |
| Failed steps | 75 / 5,910 (1.27%) | 75 / 5,874 (1.28%) |
| Retry admissions per result | 16 / 38 (42.1%) | 16 / 38 (42.1%) |
| Stalls | 1 | 1 |
| Open excluding deferred / visible inbox | 3,718 / 942 | 3,708 / 934 |
| Unmerged task refs / pending merge verification records | 201 / 1,343 | 201 / 43 |

The windows overlap. The scheduler was held and all seven verified deliveries came from older work. Both windows contain the same 384,943,321 recorded tokens. The ratio change reflects additional closes. Twelve strong closes await linked checks, two closes had a later gate refusal and four lack strong evidence. Unpriced rows, missing usage and external repairs preclude a total cost comparison. Seven verified deliveries equal 1.4% of the target.

Run 8c7ed3ec3b7a7836 on 090fbd5247 ran 35,586 tests across 5,580 classes in 1,703.3 seconds and used 8,966.42 CPU seconds. Nine classes failed. No groups were skipped through caching, joining or admission. The failed probe granted no linked credit and all 43 merge records kept their additional obligations.

An isolated native experiment at tree 7904d40155 ran 73 tests across ten classes once, with no cache, joining or missing tests. The first shape stage took 72.724 s. Three subsequent lookups took 0.3845, 0.3801 and 0.4378 s. All four linked requirements remained pending. The 99.47% drop to the median lookup applies to this repeated stage under concurrent load. The trial used fixtures and measured no end-to-end throughput.

The nine failed classes and five adjacent classes passed together on 49c99398ca. All 341 tests ran in 36.5 s under the same explicit launcher configuration. Five failures involved fixture redirection, one involved a repeated warning, two involved incomplete review objects and one involved function-name collisions in the privacy audit. The inventory rules and existing refusals remain in force. This retest does not constitute whole-suite approval.

* In the 24 MB project ledger sample from December 14 09:32 through December 17 16:25 UTC, 61 of 69 planning refusals and all 18 escalations involved missing task entries. In fixtures the maximum failed attempts fell from four to three, and losing a local route produced zero paid fallback calls instead of one. Among 267 automatically scoped tasks, inferred runner references fell from 28 to 22. Direct pairwise overlaps fell from 2,054 to 1,924 when file sharing was disabled. With normal sharing they stayed at 324.
* T-14564 reproduced 100 s and 115 s of simulated waiting against a 63 s median. Both stopped at 63 s without issuing a verdict. T-14622 reproduced two false merge reports, including inheritance of a parent checkout. The repair passed both cases and all 141 recovery tests. A clean train fold now invokes one trial merge instead of two. Eight abnormal or truncated outputs were mishandled before the fix. All eight are now refused.
* In 24 paired Stop samples the median fell from 64.3 to 59.7 ms and p95 from 74.3 to 72.6 ms. In 32 pairs per size on simulated writes, the 512 KiB p50/p95 fell from 35.6/46.7 to 34.8/39.7 ms and 2 MiB from 44.8/58.1 to 39.7/44.0 ms. These are isolated measurements. The live 150 ms budget still needs confirmation under representative load.

### Local changes and rollback

Each row gives an integration commit and its targeted test count. Counts overlap. Revert affected commits from the bottom up on a new branch with `git revert -m 1 <commit>` for merges and `git revert <commit>` otherwise. Keep evidence and original branch tips. Run the corresponding checks and a full verification before returning a reversal to integration.

| Commit | Change | Checks |
|---|---|---:|
| e3785c51c5 | Attribute a late repair across independent, byte-matching merges | 156 |
| 0a8a376082 | Reject silent, partial, skipped or failed linked verification | 189 |
| 17b4edc3cf merge | Account for startup and reduce duplicate hook parsing | 188 |
| a67bc8830e merge | Recover six scratch, sandbox and guard fixes | 219 |
| a325bebfb3 merge | Local steering and bounded event replay | 275 |
| 5f40c7a790 | Share a cold shape result for unchanged inputs | 215 |
| 338fe9ccd1 | Reject unreadable or inherited worktree roots before recovery | 178 |
| 59f79b6251 merge | Reserve planner budgets and prevent repeated or misrouted attempts | 241 |
| a2f610cad2 merge | Coordinate independent lane edits and bound train map and driver reads | 252 |
| c25147f551 merge | Validate merge simulations on all three train paths | 124 |
| a2b4708e54 | Separate criterion dispatch from generic process calls in privacy checks | 51 |
| e6f13517c2 | Isolate test fixtures from launcher account settings | 92 |
| 8ce3928ecd | Separate repeat notices from randomized trust rejection | 139 |
| 51c6429dad merge | Hold missing task metadata or history before review or retry | 68 |
| a1d78f67df merge | Bound cumulative waits for release tests | 285 |
| 2426c1481d merge | Exclude repeated checks from inferred scope and verify named source | 105 |
| 49c99398ca merge | Add isolated doctor and replay diagnostics | 38 |

## December 17 UTC · Queue recovery, resource pressure and verification

| Trailing 24 hours ending December 17 UTC | 13:17:11 | 16:10:48 |
|---|---:|---:|
| Verified completions / total closes | 4 / 14 | 7 / 25 |
| Strong closes, including deferred checks | 10 | 19 |
| Step latency p50 / p95 (ms) | 62 / 38,676 | 62 / 38,676 |
| Recorded tokens per close | 27,495,952 | 15,397,733 |
| Recorded tokens per verified completion | 96,235,830 | 54,991,903 |
| Failed steps | 75 / 5,910 (1.27%) | 75 / 5,910 (1.27%) |
| Retry admissions per result | 16 / 38 (42.1%) | 16 / 38 (42.1%) |
| Stalls | 1 | 1 |
| Open, excluding deferred / visible inbox | 3,718 / 942 | 3,708 / 934 |
| Unmerged task refs / pending verification records | 201 / 1,343 | 201 / 43 |

Seven verified deliveries are 1.4% of the daily target. All seven were recovered work. The same 28 starts have no completed result in either window. The same 384,943,321 tokens appear in both. The lower ratio reflects additional closes. The overlapping windows include a paused scheduler, exclude external repair costs and cannot establish autonomous progress. Twelve of 19 strong closes still need linked checks. Four other closes were weak and two had a later gate refusal.

* T-11127 and T-14669 passed their native finish checks. The latter's two attributed reversals were detected. Their affected-test stages took 108.0 s and 246.6 s with concurrent work. T-3606 passed 507 tests in 306.6 s, including 136 s waiting for slots. The final gate compared 19 changes including a separate batch fix. Six isolated reversals of its own patch produced three assertion failures and three runs with errors. Only the wider native check can settle it under current rules.
* A read-only comparison over 335 lane records changed the handling of eight. Five changed tips became eligible for review. Three unchanged requests remained held. Repeated review prompts for the same spent request fell from two to zero over two simulated polls.
* In a replay of Sampo's ordered queue the lead's eight-row view fell from 139,820 to 4,288 bytes and the ten-row view to 4,852. All 108 dangling labels remained visible. A limited inbox fell from 121,062 to 1,109 bytes. In six paired runs, four stored checks with separate receipts took a median of 205.65 ms grouped versus 331.25 ms individually (37.9% faster). These measure rendered input and local process time. Live token savings remain unknown.
* Twenty-five scratch directories with dead owners occupied 9,022 MiB. The root filesystem had 12 GiB available. Removing 13 reproducible Sampo checkouts without force recovered about 4,733 MiB of available space. Two interrupted test verifiers left two directories and both locks before the change and zero afterward. An isolated disk refusal had caused a real revert in the fixture. The repaired verifier retains the pending merge.

To undo, branch from integration and revert affected changes in reverse dependency order. Use `git revert -m 1 <commit>` for a merge and `git revert <commit>` for an ordinary commit. Preserve logs, task records and actual test results. Rerun the matching verification before integrating a reversal. Focused selections overlap.

| Commit | Change | Checks |
|---|---|---:|
| 166362072b merge | Pin the returning commit through lock waits | 166 |
| 4e8fc0aa7e merge | Coordinate pilot retry, escalation, pending review and ownership | 344 |
| c2e102f9d8 | Refuse plugin results without test execution | 101 |
| 95c7cad307 merge | Limit queue and inbox views and group criterion checks | 221 |
| aaa44ac5f0 merge | Hold on disk exhaustion and unwind interrupted verifiers | 331 |
| ec7145abd1 | Associate linked checks with a fresh, complete native probe | 151 |

The next three milestones cover combined verification, branch recovery and unattended evaluation. See docs/ROADMAP.md. The latest complete native result below applies to a874365fb3. Focused checks for subsequent changes have separate coverage.

## December 17 UTC · Verified suite and recovery at 15:56

| Rolling day ending December 17 UTC | 13:17:11 | 15:56:00 |
|---|---:|---:|
| Verified completions / closes | 4 / 14 | 7 / 23 |
| Strong closes including those with checks outstanding | 10 | 17 |
| Deferred linked checks among strong closes | 6 | 10 |
| New starts finished / started | 0 / 28 | 0 / 28 |
| Step p50 / p95 in ms | 62 / 38,676 | 62 / 38,676 |
| Recorded tokens per close | 27,495,952 | 16,736,666 |
| Recorded tokens per verified completion | 96,235,830 | 54,991,903 |
| Failed steps | 75 / 5,910 (1.27%) | 75 / 5,910 (1.27%) |
| Repeat admissions per result | 16 / 38 (42.1%) | 16 / 38 (42.1%) |
| Stalled tasks | 1 | 1 |
| Open excluding deferred / visible inbox | 3,718 / 942 | 3,710 / 934 |
| Unmerged task branches / unsettled post-merge records | 201 / 1,343 | 201 / 43 |

Both windows use the stricter rule from f47f6b63f4. The earlier sections used strong closes. We now require current done status and complete linked evidence as well. The same 384,943,321 recorded tokens appear in both windows, including 350,601,479 cache reads. The improvement in tokens per result comes from recovering older work. These overlapping windows do not establish daily autonomous speed or a cost reduction. Thirteen rows were unpriced and 23 lacked token totals. External repair costs are excluded.

The uncached whole suite on a874365fb3 passed the native gate at 15:44:30 UTC. Run cecd286426b5ba0f executed 35,377 tests across 5,573 classes with zero failures, skipped classes from cache, joined runs or unrun groups. Six low-priority slots consumed 11,069.43 CPU seconds in 1,991.4 elapsed seconds. The runner permits expected failures. T-11127 exposed five such cases. The new probe patch converts those into ordinary passing assertions. The previous two complete runs had 253 failures and one failure respectively. This pass covers a874365fb3 only.

An independent reread matched 1,300 of 1,343 pending records to that suite, every original task link and exactly one delivery token per record. The records cover 1,206 distinct tasks, 906 already done. Green receipts rose from 608 to 1,908. The 43 left over require six additional checks each. These counts measure verification debt. The rolling day still has seven verified deliveries.

A separate unattended isolated trial ran 500 scripted fixtures through the CLI in 20 batches, peak concurrency three, over 729.304 seconds. It had 500 verified results, no false completions, retries, stalls or unmatched starts. The previous two-worker trial took 616.081 seconds and the serial trial 396.357. Host load differed. This test exercises orchestration. No models wrote code or planned these fixtures.

Four real closes since 14:39 covered T-11366, T-12516, T-11457 and T-11556. Two individual shape checks took 43.2 and 55.5 seconds. Four read-only proof lookups on the delivered checkout took 0.192–0.234 seconds (median 0.224). A changed tree invalidates reuse. The new Stop scan reduced median hook time from 73.8 to 69.85 ms over 40 paired samples. The wall p95 increased from 85.4 to 87.3 ms. Keep measuring the 150 ms budget under load.

Use a repair branch from integration. Undo dependent changes newest first. Use `git revert -m 1 <commit>` for rows marked merge and `git revert <commit>` otherwise. Preserve task evidence, run the corresponding regression checks, then integrate. The counts below overlap.

| Commit | Change | Focused checks |
|---|---|---:|
| d804d031b3 merge | Preserve handoff until launch, pin returns and explain missing ones | 126 |
| 77b8a5e82d | Keep outcome history through valid cycle splits | 54 |
| 0d410681f4 | Reuse delivered shape proof with exact identity | 102 |
| fc80b0db3b merge | Recover T-8908 hook consent and worker launch protections | 208 |
| 2bc923c31d merge | Adjust batch membership from outcomes and bisections | 74 |
| cfb02027ed | Bound lost probe retries and compare genuine failures on clean base | 28 |
| 19c99c136a merge | Refuse blocked publication and show active lease waits | 120 |
| acea44e158 | Date strict proof by actual run and deduplicate revision reads | 125 |
| c4fe2a89e7 | Claim periodic Stop checks once per interval | 111 |
| 6b5e27111b | Separate aged verification from supplemental work | 237 |
| 0d10d4316b | Retry outstanding extras on a delivered revision | 122 |
| 1eeb98d41b | Preserve Python comment boundaries in malformed scripts | 204 |
| b25091afbf | Give daily filing priority to runnable work | 254 |
| eef3abf869 merge | Preserve required checks in both planner schemas | 115 |
| 2d923152c7 merge | Surface stale branches for explicit review | 91 |
| 20a48bc01e | Require outstanding UI and Python checks together | 199 |
| ccdfa27fcc | Serialize ownership checks before creating local lanes | 154 |

The next three milestones in docs/ROADMAP.md address supplemental proof, historical merges and independent model evaluation.

## December 17 UTC · Counting completed checks and reducing duplicate work

| Rolling day ending December 17 UTC | 13:17:11 | 14:39:04 |
|---|---:|---:|
| Verified completions / closes | 4 / 14 | 7 / 19 |
| Strong closes including those with checks outstanding | 10 | 15 |
| Deferred linked checks among strong closes | 6 | 8 |
| New starts finished / started | 0 / 28 | 0 / 28 |
| Step p50 / p95 in ms | 62 / 38,676 | 62 / 38,676 |
| Recorded tokens per close | 27,495,952 | 20,260,175 |
| Recorded tokens per verified completion | 96,235,830 | 54,991,903 |
| Failed steps | 75 / 5,910 (1.27%) | 75 / 5,910 (1.27%) |
| Repeat admissions per result | 16 / 38 (42.1%) | 16 / 38 (42.1%) |
| Stalled tasks | 1 | 1 |
| Open excluding deferred / visible inbox | 3,718 / 942 | 3,713 / 934 |
| Unmerged task branches / unsettled post-merge records | 201 / 1,343 | 201 / 1,343 |

Both windows use the stricter rule from f47f6b63f4. The earlier sections used strong closes. We now require current done status and complete linked evidence as well. The same 384,943,321 recorded tokens appear in both windows, including 350,601,479 cache reads. The improvement in tokens per result comes from recovering older work. These overlapping windows do not establish daily autonomous speed or a cost reduction. Thirteen rows were unpriced and 23 lacked token totals. External repair costs are excluded.

The second native uncached suite on ad3ed8b280 finished at 15:04:27 UTC. Run 0172238bfe752a0c executed 35,347 tests in 5,568 classes, with zero cached, joined or missing and one failure. The earlier 34aa66eb9b run had 253 failures across 212 groups. No receipts were issued for either run. The remaining case reproduced separately. A deadline assertion now checks the exact second against the stored event. All 84 switch and budget checks passed. The new lookup recognizes the batch's target even when its oldest merge holds the claim. It avoided one duplicate suite in a two-lane test and kept the failing lane open.

In 40 interleaved pairs after one warm-up, the median SessionStart on an unchanged tool inventory with no matches fell from 93.98 to 83.02 ms (11.7%). Median CPU time fell from 93.07 to 82.34 ms. One full 20-sample hook diagnostic still missed the Stop limit at 161.6 ms against 150. A traced run measured 72.0 ms. The earlier full diagnostic also missed at 157.0 ms. Keep the limit. The comparisons ran in isolated homes with network disabled.

The direct retry picker passed over 34 of 120 unchanged refusals in a snapshot comparison, a 28.3% reduction in eligible starts for that sample. The shared operating rules fell from 6,144 to 5,652 bytes and from an estimated 1,561 to 1,433 tokens. Neither test measured live model quality. T-13710 and T-13709 passed all nine mutation checks in total. Both still require linked evidence.

For rollback create a repair branch from the current integration tip. Revert only the affected commit and any dependent changes in newest-first order. Use `git revert -m 1` for cfbb94ccab and 973b236638, and `git revert` for the other entries. Retain task logs and receipts and run the corresponding checks before integrating.

| Commit | Change | Focused checks |
|---|---|---:|
| c026787846 | Exact deadline regression | 84 |
| 9e953ebbc1 | Detect the live strict batch during a sweep | 152 |
| fe093f537e | Cache complete negative tool lookups | 40 |
| 8d73bfbe62 | Isolate the pilot ordering regression | 28 |
| b1b3574a0f | Reject empty selectors as proof | 109 |
| cfbb94ccab | Release the train lock during retries and revalidate claimed work | 48 |
| 5268d8a837 | Recover an exact prefix after interrupted publication | 253 |
| 973b236638 | Reduce duplicate instructions and document enforcement | 154 |
| f47f6b63f4 | Reconcile throughput, forecasts and inbox state | 143 |
| 8b3fc387e9 | Require complete linked evidence | 74 |

Selections overlap. Reverting a reporting change also changes the metric definition. Reverting a proof guard can bring back false positives. The next three milestones cover certification, mixed-history recovery and autonomous quality measurement in docs/ROADMAP.md.

## December 17 UTC · Recovering work and repairing the verifier

| Rolling day ending December 17 UTC | 13:17:11 | 14:25:09 |
|---|---:|---:|
| Strongly verified / total closes | 10 / 14 | 13 / 17 |
| New starts that finished / starts | 0 / 28 | 0 / 28 |
| Step p50 / p95 | 62 / 38,676 ms | 62 / 38,676 ms |
| Recorded tokens per close | 27,495,952 | 22,643,725 |
| Recorded tokens per strong close | 38,494,332 | 29,611,025 |
| Failed steps | 75 / 5,910 (1.27%) | 75 / 5,910 (1.27%) |
| Repeat admissions per result | 16 / 38 (42.1%) | 16 / 38 (42.1%) |
| Stalled tasks | 1 | 1 |
| Open excluding deferred / visible inbox | 3,718 / 942 | 3,715 / 934 |
| Unmerged task branches / pending merge checks | 201 / 1,343 | 201 / 1,343 |

The windows overlap. Both had 384,943,321 recorded Sampo tokens, 13 unpriced rows and 23 missing token counts. The lower ratio comes entirely from closing older work. No live cost saving, faster autonomous completion or 500-per-day pace has been demonstrated. These figures exclude the cost of the external repair session.

T-13700 and T-13712 are done with strong evidence. Each recorded five runs, no typed proof and both review lenses. T-13700 adds a persistence test. It fails at the missing API on d52f51d70a and passes with the API on f935b5f7c7. It makes no claim about which product change implemented the API. T-13712's draft fixture failed on 4e206c857d and passed on f6b8ade56a. The close calls took 54.7 and 144.2 seconds. Both called out missing actionlint on PATH. I checked the existing private binary against its recorded SHA-256 and separately ran v1.7.9 on .github/workflows/test.yml successfully. The user PATH was unchanged.

T-12809 also reached a strong close. Its three same-backend planner and builder tests ran on 34aa66eb9b and checked changed prompts, refusal context after reload and the stop before a fourth paid call. The clients were simulated. T-12807's two focus tests failed on 371b0a66b8, passed at 1d57aceeeb and passed again on integration along with a separate worker feedback test. The historical scope still selects 907 changes, so that request stays open. T-13709, T-13710, T-13699 and T-13713 also hold original failure and current passing evidence. They await independent closure checks.

The old lane plugin printed done and logged task_done for T-13773 at 13:47:49 UTC. Its actual status is verifying. The requested comparison passed, with no change to merge. There is no matching merge on foreman/build. The delivery counter consults the current brief, so T-13773 is excluded.

The full 34aa66eb9b run finished at 14:01:51 UTC. Sampo recorded 35,270 tests, 5,563 groups, 253 failures across 212 groups, zero not run, zero cached and zero joined. It consumed 10,489.8 CPU seconds in 2,052.7 seconds of suite time. The separate private-runtime retry on the same revision passed 207 groups and exposed four other causes in the remaining five. With those causes addressed, all 212 groups passed at 34b947b268 with 1,556 tests in 352.0 seconds. This was a four-slot local run with the runtime setting omitted again and no joined or cached tests. It still accumulated 313 seconds waiting for slots. The private logs are gate2115.path, retake2144.path and retry2163.path. The partial replay cannot certify a whole tree.

### Verified changes and rollback

The following are checks on individual revisions. Suites overlap. Keep all native receipts and the original ledger intact. Revert newest changes first on a fresh branch and rerun the relevant checks before any local integration. The paused service and operational decisions are in DECISIONS.md.

| Local change | Verification and limit | Undo on a new branch, in reverse order |
|---|---|---|
| Reuse a strict receipt on interrupted publication | 263 checks. A hard stop after 257 records in a 1,343-record replay needed one suite and six distinct additional commands across the restart. | `git revert dd8e6ee5f0` |
| Separate task index versions | 138 checks. In a controlled legacy-writer replay, median reader CPU fell from 998.8 to 148.0 ms. | `git revert e40ec65798` |
| Earlier task attribution and ancestry | 160 and 148 checks. Two historical fixtures selected 6 and 7 reversals instead of 152 and 15. Ambiguous T-5151 stays open. | `git revert 95667a1f85`, then `git revert -m 1 35f3d00a4d` |
| Lane directory validation and lead-turn cost | 68 and 78 checks. The 1,343-lane lookup over 6,000 replies took 13.7 ms vs 477 ms in a fixture, with the same result. | Revert merge 4f0f810905 then 6791e6b768 with `-m 1`. |
| Shared timeouts and failed extra checks | 217 and 267 checks. Three consecutive timeouts hold. A real failed extra cannot certify its owner or force one run per older merge. | Revert 2f58d3a08f before the ancestry change above, then 0b6b7c8dcb. |
| Shared daily autonomous concern cap, priority and archive visibility | 200 checks. Existing open requests, user and safety filings keep their own rules. | `git revert -m 1 df8dbd517a` |
| Accurate time windows and current station readings | 314 checks. The mixed-log display recovered 4,001 calls instead of 1,334. A late poll retained the latest waiting count of 8. | `git revert -m 1 7ea39f3b39` |
| Headless fixture, scorecard and pytest isolation | 98, 39 and 76 checks. A separate headless run passed 130 tests without an inherited runtime. | Revert 67ba042da7, c26083405c and a2ce239a87. |
| Refusal notices and lead pane protection | 117 checks. No live typing was attempted. | `git revert -m 1 4b5cfb8422` |
| Close message, latest commit attribution | 59 checks. A later edit to the same path no longer takes credit for the earlier task. | `git revert abfe01b0f4` |
| Exam author authorization and prompt inventory | 45 checks with stubbed clients. Price and local profile eligibility are checked before each call. | `git revert -m 1 ba7e9a501b` would restore the authorization gap. Keep model calls off during rollback. |
| Exact parent proof and batch landing regression coverage | 148 and 71 checks. Two original reversals caught for T-13710 in a private checkout. Separate T-13709 controls detected all seven edits reversed individually. | Revert 0d17ae0fd3, then `git revert -m 1 ac75f2c91f`. |
| Bounded multilingual reviewer prompts | 88 checks. The safety-labelled stress excerpt fell from 73,719 to 20,000 characters and kept the late language note. | `git revert -m 1 34b947b268` |
| Read-only recovery scan | 80 checks. Thirteen eligible requests yielded four leads and 21 test names. The report neither executes those tests nor closes a task. | `git revert -m 1 e7257ec77f` |

### Next three milestones

Certify the eligible merge backlog in the normal verifier. Resolve overlapping ownership and superseded implementations with explicit tests. Measure local planner, build and review quality plus cost in a supervised comparison before the unattended throughput trial. See docs/ROADMAP.md for the release criteria.

## December 17 UTC · Three recovered tasks and the remaining limits

**What reached local integration.** The deadlock repair released 106 members and kept their final checks. T-5324 closed with an ok rating. T-5009 and T-5021 closed with strong evidence. Sampo spent 203.1 and 193.5 seconds respectively on their successful close calls. Both still rely on the next full gate for the broader linked suites. T-5151 remains open after a 738.9-second refusal despite 96 passing acceptance tests.

| Rolling 24 hours ending Dec 17 UTC | 11:50:07 | 13:11:55 |
|---|---:|---:|
| Strongly verified / total closes | 8 / 11 | 10 / 14 |
| New starts that finished / starts | 0 / 28 | 0 / 28 |
| Step p50 / p95 | 62 / 38,676 ms | 62 / 38,676 ms |
| Recorded tokens per close | 34,994,847 | 27,495,952 |
| Recorded tokens per strong close | 48,117,915 | 38,494,332 |
| Failed steps | 75 / 5,910 (1.27%) | 75 / 5,910 (1.27%) |
| Repeat admissions per result | 16 / 38 (42.1%) | 16 / 38 (42.1%) |
| Stalled tasks | 1 | 1 |
| Scheduling units in a cycle | 35 | 0 |
| Open, excluding deferred / visible inbox | 3,720 / 942 | 3,718 / 942 |
| Unmerged task refs / pending strict proofs | 201 / 1,343 | 201 / 1,343 |

No live speed or cost improvement can be inferred from these counts. The recorded 384,943,321 tokens are unchanged, the two new strong results recovered earlier implementations and the scheduler remained paused. An earlier preview mistakenly appended 130 log lines to 128 tasks. I restored their original bytes before the journaled repair. See DECISIONS.md before undoing any queue change.

The native rating is evidence at task level. The file-link reporter still warned about bench.py and cli.py on T-5009 and cli.py on T-5021. T-5009's documentation was outside the mutation check. The reporter also flagged the lack of failures in the normal runs. Separate negative controls exposed the original problems. I left the warnings intact and kept the full gate pending.

**Why the fixes help.** A trial on the same revision reduced T-5009's mutation list from 252 to 10 changes. The first run detected a missing project isolation check and stopped after seven, with six proven. I added opposite outcomes for the same replay ID in two projects. All ten reversals then failed as intended. The intake fix passed 18 capture tests including five false-join cases. Review prompts shrank from 8,293 to 7,380 characters on one long-path fixture. A separate 2,600-line example now fits the existing 65,536-byte review budget. These are controlled results. No live quality comparison or measured token savings yet.

**Offline run.** The private checkout of 84e56f18bb ran 35,173 tests across 5,554 classes in 4,049.6 seconds with five workers. It reported 64 failing classes. Keeping the revision fixed and using a fresh private home with working terminals, Chromium and namespace support, 58 of those 64 passed. The six remaining failures were reviewed on the repair branch. The final selection ran 201 tests in 89.7 seconds on 54d26b7447 with all six classes included, no skips reported and all tests passing. This was a diagnostic. It provides no production receipt and does not demonstrate a live unattended session.

| Change | Rollback on a tested branch |
|---|---|
| Terminal panel loop, Chromium gate, repaired command index | Reverse 31b643be82 and 2b380c9ed2. Keep 9a2d30ee66 while session refresh exists. |
| Yardstick replay and documentation | Reverse 5bb731cbf7 and 35f9346958. Recheck T-5009 if its behavior changes. |
| Truthful capture joins and bounded proof | Reverse 11e0b06c76, 9489288fa6 and caee958fd9 individually, or revert the combined change with git revert -m 1 deda7b1645. |
| Service path, scratch protection, SSH control location | Reverse 2c0bf43700, f167ee1f51 and a9017694f0 separately. Preserve equivalent safety checks. |
| Resolver handoff and real ownership fixtures | Revert 5c8e4e2d4d with -m 1. The previous startup race will return. |
| Shorter, complete review prompts | Revert 54d26b7447 then 6a4013b5ce with -m 1. |

**Next three milestones.** Certify the merged tree and settle matching receipts. Recover the oldest ready returns and resolve remaining proof gaps. Benchmark routing and run a bounded unattended session when the hold is lifted. Acceptance conditions are in docs/ROADMAP.md.

## December 17 UTC · Circular wait removed, one original request closed

One **35-unit circular wait** across 33 batches and 228 members fell to zero. Of 106 released tasks, two still need each other and now share T-14671. Every existing criterion, task status and evidence line survived the repair. T-5324 subsequently closed after four generation tests passed. Its two run records and self-audit qualify for the ok rating. No strong completion was added.

| Rolling day ending UTC | 11:50 | 12:27 |
|---|---:|---:|
| Strongly verified / total closes | 8 / 11 | 8 / 12 |
| Step p50 / p95 in ms | 62 / 38,676 | 62 / 38,676 |
| Recorded tokens per closure | 34,994,847 | 32,078,610 |
| Recorded tokens per strong completion | 48,117,915 | 48,117,915 |
| Failed steps / observed steps | 75 / 5,910 | 75 / 5,910 |
| Repeat admissions / result sessions | 16 / 38 | 16 / 38 |
| Stalled tasks | 1 | 1 |

The same recorded token total underlies both columns. Consumption did not fall. There are 3,720 open briefs, 942 visible inbox entries, 201 unmerged task refs and 1,343 pending proofs. Zero of 28 new starts have a verified completion in these windows. The scheduler remained paused. A 500-per-day rate, an uninterrupted production session and any advantage over a frontier model remain unproved.

| Local change | Evidence and tradeoff | Reverse on a checked branch |
|---|---|---|
| Batch repair and independent checks | 129 journaled writes including the new host, then zero integrity findings. An early preview wrote 130 unintended log lines across 128 files. Restored the originals before the intentional repair and tested that planning makes no writes. | Follow DECISIONS.md first. Preserve later evidence. Revert a4b613cf01, f3a28a32f6 and 6cc57322dd after migrating obligations. |
| Prevent later waits | Three reproduced failures now rejected. 191 tests passed including the legacy cycle fixture. | Revert 8e9d467dd1. |
| Partial checks | An isolated mixed skip and pass previously closed automatically. Now it stays open. The runner selection passed 109 and the strict evidence selection passed 71. | Revert 9fb5cdb0c6 then 2105946bbc. |
| CPU and lock handling | Background spin and session tests passed 20. Lock and adjacent checks passed 55. With a real held lock and simulated time the optional waits fell from 120 to 2 seconds. A separate 60-second ledger wait went from 6,004 to 697 sleeps. | Use git revert -m 1 on d7930e9402 and b2163f3171 respectively. |
| Model context and card calls | The local default listing fell from 14,790 to 1,003 bytes and JSON from 84,919 to 7,439. Matching added about 0.36 s to listing. The caller example went from a 32 MiB failure to 1.6 s. The card, vector and queue selection passed 513. | Use git revert -m 1 on e3fa9cab56. Revert 2fba61241a separately for tied vectors. |
| Exams | A named reference once missed behind 130 newer entries took one preflight read instead of 128. Grading and comparison checks passed 106. No live grading. | Use git revert -m 1 on 430c011f0f. |
| Update and session controls | 129 checks passed. Daily updates only on eligible release installs. Explicit local session delivery requires a fresh idle owner. No services changed. | Use git revert -m 1 on 3b80769602. Disable release updates first with sampo update --auto off. |

Selections overlap. Counts are per run. docs/BASELINE.md includes the denominators and docs/LANE_REVIEW.md separates superseded work from outstanding approvals. The next milestones are a certified train on a stable tree, recovery of existing work before dispatch and a controlled comparison of model routing and sustained output.

## December 17 UTC · Integrating independent branches and recovering interrupted verification

**What changed.** The local build now reserves changed files before starting conflict workers, checks for changed work again before spending an attempt, and applies one backlog rule to both new and resumed lanes. A verdict stays tied to the task and verification inputs observed at the start. An interrupted batch can reuse the exact complete proof, including extra commands. The repair retains the existing train, review requirements and publication locks.

| Rolling 24-hour observations | Dec 14 at 23:30 | Dec 17 at 11:24 |
|---|---:|---:|
| Verified completions / all completions | 10 / 37 | 8 / 11 |
| Step p50 / p95 | 111 / 96,773 ms | 62 / 38,676 ms |
| Tokens per completion | 7,097,751 | 34,994,847 |
| Tokens per verified completion | 26,261,679 | 48,117,915 |
| Failed steps | 294 / 38,769 (0.76%) | 75 / 5,910 (1.27%) |
| Repeat admissions per session result | 54 / 121 (44.6%) | 16 / 38 (42.1%) |
| Stalled tasks | 11 | 1 |

**Operational result.** These are different rolling populations. The latest day includes earlier sessions. No work launched during the repair experiments counted toward production. All eight verified tasks were from earlier starts. Zero of 28 new starts finished. The 11:05 and 11:24 snapshots agree. The count of 3,720 open tasks overlaps the 942 inbox entries, 201 unmerged task refs and 1,343 pending verification records. The original scheduler remains paused. No release, model adoption, sustained production speedup or 500/day throughput is established. A rate of 500/day would require 62.5 times the observed eight, averaging one verified completion every 172.8 seconds across all workers.

**Measured improvements.** A simulation using 18 actual incoming diffs went from four repeated paths among six starts to zero among five. The original rule charged ten of 21 returns against the resume limit. The new rule excluded nine review holds and counted the one unknown checkout. A cold lookup took 1.458 seconds and repeat reads took 20 and 21 ms. In a disposable repository with 1,343 records and six supplemental checks, a crash just before event seven used to execute fourteen commands. It now executes seven in total, a 50% reduction in that scenario. All 1,343 receipts arrived once, including the interrupted one. The late crash and uninterrupted controls also passed. The three scenarios took 12.236 seconds including setup. The replay has no rebuilt histories. The live 870 reconstructed records still need a fresh probe.

| Repair | Verification or limit | Rollback with git revert on a checked branch, in listed order |
|---|---|---|
| Worker admission, path reservations and review freshness | Two stale cases went from reaching the model stub to no launches. Verified the normal one-attempt return, cooldown, cap and dead owner replacement. | da0816daad, 5e7c6c5c3c, 3a6844767d, 84288be838 |
| Receipt reuse, hold and publication | Two changed-input cases formerly went green. Both remained pending while unchanged records completed. | 6a8b7a48ab, 3410776350, 8f85c566ea |
| Queue progress, worker stamp and sweep timing | A fresh state change prevents a stale stop. Dispatch needs one fewer lock. A failed timer write no longer causes another sweep after one second. | bf06b1db49, ca2419e627, 2b78195459 |
| Ledger order, concerns and test selection | Re-reporting stays open. A fresh request is found behind 48 stale rows. A diverged lane selects one relevant file instead of four in the regression test. | 06e982a1ac, f3e0cf2471, 29fd28e7e7 |
| Linked paths, command checks and stable timing | Preserve both home and lane confinement. Test unresolved commands under both program names. Cold writer-index build took 7.425 CPU seconds on a private source copy. | 2d5b281c00, d6d8b29c25, 717569a1c5, a65a6909a7 |
| Landing evidence and usage | The seven-day sample had 31 trains, 26 lanes, 1.43 lanes per train-hour. Of 100 distinct landed tips, all lacked exact retained proof. Four synthetic out-of-range clocks are now accounted for. | 508aac7c17, bd57327bd9, 131b8b7d01 |
| Benchmark and site versions | One release probe per authorized sweep or comparison, with a three-second limit. Mixed and unknown releases remain visible. | a47e717fd3, 5580d0b765, 31894d4984 |
| CLI startup | Five warm-up helper tests cover dry run, source identity, changed source with a restored timestamp and unsafe destinations. | Stop invoking the optional helper and revert ade488d539. Python checks existing entries against source hashes. |

**Startup cost in the scheduler.** Four offline runs of `python3 scripts/sampo_trial.py --count 100 --batch 25 --width 3` used the same trial and reporting code in read-only checkouts. Three workers ran concurrently at peak. In each run the scripted worker had to record a failing check, commit a correction and pass the check. All 100 launches matched verified tasks and committed values in each run. There were no stalls, retries or unmatched launches.

| Checkout and initial bytecode | Total seconds | Seconds inside the four scheduler runs |
|---|---:|---:|
| 63257a5293, none | 398.841 | 349.455 |
| da0816daad, none | 406.299 | 352.156 |
| da0816daad, 13 changed modules only | 245.907 | 213.937 |
| da0816daad, prior test checkout with unmeasured cache contents | 103.212 | 97.116 |

The cold candidate took 1.9% longer than the cold baseline. Precompiling just the changed sources reduced elapsed time by 39.5% against the cold candidate and 38.3% against the cold baseline. Compilation took 0.932 seconds outside the timer. Each configuration ran once. The old checkout and the 13-module run used CPUs 4–6 and 12–14. The cold candidate used 0–2 and 8–10 and overlapped portions of both runs. Load varied. The prior test checkout is a separate observation with unknown cache coverage. These fixtures do not measure coding quality, token use or production throughput.

A separate experiment on a private copy timed 20 fresh Python processes per condition after a warm-up. Importing core, cli, lanes, serve, train and fmguard with bytecode writes disabled took 891.1 / 967.4 ms at p50 / p95 without bytecode, 766.3 / 920.8 ms with 759 unchanged modules compiled and 165.9 / 167.7 ms after compiling the remaining 13. Those 13 took 1.027 seconds to prepare and reduced median import time by 78.4%. All 13 passed the bytecode guard.

**Test scope.** The 3a6844767d integration passed 3,459 tests in 338.7 seconds. An additional prerequisite selection on 7117536f2f passed 2,404 tests in 825.8 seconds. The T-6738 merge test passed all 20 independent process runs. The final code on da0816daad passed 2,483 tests in 339 classes in 222.0 seconds (852.8 CPU seconds). It included the guard selection, the seven shared repository checks, lock and dispatch regressions, launch-aware review, and the batch receipt and hold tests. The script and privacy selection passed 114 tests including five for the optional cache refresh. The selections overlap. No result was imported into production. DECISIONS.md records the reverted resolver change and why the earlier guard selection failed. At 11:26 UTC all 341 backup hashes and recovery journals matched. The scoped state check found zero issues and process identity confirmed the scheduler was paused. All 1,343 pending revisions were present in the local history, 43 owed six authorized checks, and none of the 42 old full-run records qualified for strict reuse.

**Combined repository check.** On 95e5b6f09b the seven modules in the short post-merge check passed, with 421 tests reported across 78 classes in 152.3 seconds. The runner used three jobs and a disposable checkout. Earlier diagnostics failed when isolation changed file ownership, compiler inputs or the hook's trusted temporary root. DECISIONS.md records the causes and HANDOFF.md contains the host check. No trust rule or test was relaxed. The short run is separate from the pending uncached full suite.

**Next three milestones.** Complete one uncached verification with the supplemental gates and reconcile every eligible receipt. Break the 35-unit wait while preserving existing reviews and verification steps. Benchmark held-out local and assisted coding, planning and review on the same tasks, then measure a full production day. See docs/ROADMAP.md, GAPS.md and HANDOFF.md.

## December 17 UTC · Which returns actually need a merge

The full branch trial at e7eebe0c2c found 199 conflicts among 201 unmerged task branches. The remaining two would revert recovery work or modify sealed evaluation fixtures. Both previously received a modernization recommendation. Both now go to review. No original task branch was marked accepted or complete by the trial.

The new `python3 scripts/sampo_lanes.py --returned` command checked the 21 current returns in 1.289 s. It reports 18 conflicted checkouts, two clean but questionable changes and one missing checkout. It reuses Git's conflict list to arrange 84 conflict entries across 51 files into ten review rounds. Four reviews can start in the first round without sharing a reported conflict path. Task dependencies and any later edits still require a combined test. All 108 reporting and branch tests passed. See docs/LANE_REVIEW.md for evidence, DECISIONS.md for rollback and docs/ROADMAP.md for the next three milestones.

## December 17 UTC · Batch recovery through aa59f92a7b

**The integrated repair passed its targeted checks. The live queue is still held.** The Dec 17 10:41 UTC census matched the 10:08 metrics below. Eight verified closures came from earlier work. None of 28 new starts closed. The 3,720 open tasks, 942 visible inbox entries, 201 unmerged branches and 1,343 pending verification records overlap. There is no demonstrated 500/day rate or measured model quality or cost improvement. The scoped state check at 10:42 found zero issues and all 341 backup hashes matched.

**What the train can do now.** Two busy acceptance slots checked six different lanes instead of four in the same six checks. The shared verifier ran seven distinct commands for 1,343 synthetic merges, including 43 with the same six additional checks. An interruption formerly lost one receipt. Restart now recovered every task and merge pair once with no repeated commands, including a child exit between verdict 257 and its event. The normal verification replay took 3.837 s, up from 3.390 s in one comparison. The extra durability had a measurable cost. These lightweight commands measure the verifier only.

**Verification boundary.** The older private full diagnostic failed in 230 classes. Its filesystem mapping differed from the normal fence. Of 797 distinct failing methods, 33 installer cases were included in a separate 47-test passing run. A corrected replay of the other 764 left 15 classes to repair. The integrated offline run on ab4cfee372 passed 1,237 tests across 263 classes in 229.0 s (982.1 CPU seconds). The selection covered all 764, expanded the 15 classes and included related checks. The only subsequent code is the standalone two-test replay on aa59f92a7b, passing in 10.410 s. These selections do not establish that the whole suite passed on a single build. No new live verification credit was granted.

| Change | Evidence | Rollback in a checked branch |
|---|---|---|
| Recover interrupted receipt delivery and wake an idle verifier | 410 post-merge and 94 wake/recovery tests in overlapping selections, plus both scale replays | Drain pending receipt deliveries. Revert 6d9c6948e0 then 2121ba37f8. Remove the standalone replay with aa59f92a7b. |
| Reduce repeat-failure lookup | Four archive walks to one, zero for an empty archive. Earlier lessons and single priority charges retained. | Revert a4cefa5f2b. |
| Match worker discovery to the local browser helper | Three mismatches to zero over 13 conditions. Browser startup stubbed. | Revert 66ae54d014. |
| Keep reviews, planning, privacy and CLI evidence current | Missing planner test, adversary review and empty test script all block as intended. No threshold relaxed. | See DECISIONS.md for the individual fixture, inventory, site and compatibility commits. |

**Next three milestones** in docs/ROADMAP.md are one eligible production verification cohort, repair of the circular queue and a controlled model comparison on coding, review and lead tasks. Keep the scheduler paused until the requested recovery work is complete. HANDOFF.md records the exact remaining evidence and operational checks.

## December 17 UTC · Integrated changes through cb50a43d35

**The scheduling work improved parallel coverage and reduced local CPU cost. The production queue is still outstanding.** Of 201 unmerged task branches on 4a59b107a8, none had all required markers aligned without a change request. Of 1,343 pending post-merge records, 870 carry reconstruction history. That overlaps the 43 that owe six more checks. All 1,343 passed an initial ancestry and revert screen. Zero of 42 prior full-run entries qualifies for strict reuse. Do not settle reconstructed jobs from an old suite.

| Sampo in rolling 24-hour windows | Dec 14 at 23:30 | Dec 17 at 10:08, paused |
|---|---:|---:|
| Verified closures / all closures | 10 / 37 | 8 / 11 |
| Step p50 / p95, ms | 111 / 96,773 | 62 / 38,676 |
| Tokens per closure / per verified closure | 7,097,751 / 26,261,679 | 34,994,847 / 48,117,915 |
| Failed timed steps | 294/38,769 (0.76%) | 75/5,910 (1.27%) |
| Readmissions / session results | 54/121 (44.6%) | 16/38 (42.1%) |
| Distinct stalled tasks | 11 | 1 |

The later window at flow1971.json contains 384,943,321 tokens including 350,601,479 cache reads. Thirteen rows are unpriced and 23 have no token count. All eight verified completions predate the new-start cohort. These figures cannot establish a production change in speed, cost or intelligence. See docs/BASELINE.md for controlled measurements.

| Additional changes since the earlier report | Result | Undo in a checked branch |
|---|---|---|
| Bind each individual result, timeout and release to its verification attempt | Three stale-write reproductions and a changed-check hold fixed. A fifth test changes the record just before publication. 406 post-merge tests passed. | Drain workers, revert 9b05df75e0. Revert e72bb49562 for the separate log handle cleanup. |
| Resolve test modules in the actual runner folder | 35 samples on six literal selectors fell 9.3848 → 0.2936 ms median CPU. One pass over 1,989 unscoped briefs fell 2.800 → 1.151 s (58.9%). Three changed results are explained in BASELINE.md. | Revert cb50a43d35. |
| Recover missing outcomes in partial plans | 0 → 23 goal snippets across 13 briefs. Existing commands and scope retained. | Revert 77cbd4cc74. |
| Keep scoring consistent across reruns | An incompatible seed cannot replace answers. A 4/4 to 3/4 drop under the regression bar now fails. A grader version change invalidates cached scores. | Revert a93887215a, 4c6167b373, 6be513de6f. The archived map and cache changes are 5f081f4657 and 5049ba9520. |
| Normalize the opt-in worker memory controls | Both process generations received the same simulated 512 MiB target. A child PID survived an isolated exec. No live cgroup was changed. | Unset the opt-in or revert 5a55da3e35, f4960f7348 and c3b08ec3c0 together. |

The 2,278-test offline run on 4a54b2864f passed in 420.1 s (329 classes, 770.5 CPU seconds). The follow-up on e72bb49562 passed 817 tests in 152.9 s (69 classes, 286.0 CPU seconds). The log handle repair reduced eight warnings to zero in the 20 affected tests. The final scope and plan checks passed 175 tests. The pinned follow-up on cb50a43d35 passed all 687 tests in 102.0 s (78 classes, 167.0 CPU seconds). The selections overlap. DECISIONS.md records the failed intermediate runs and all other reversals, including the migration and recovery pairs.

The next three milestones are a recorded full proof with additional checks on eligible ancestors, a reviewed split of the circular work preserving every request, and a mixed-label model comparison followed by a timed unattended production day. See docs/ROADMAP.md. No operator or production scheduler was restarted by this repair pass.

## December 17 UTC · Acceptance, review and model feedback since 4a59b107a8

The December 17 09:56 UTC snapshot matches all seven values in the 09:18 column below. The scheduler was paused. The most important production result is still **eight verified closures in 24 hours and zero of 28 fresh starts finished**. Private simulations and checked repairs do not count toward 500 a day. The next timed comparison requires a new unattended window after restart.

| Failure observed | Before → after under controlled conditions | Checks and rollback |
|---|---|---|
| Parallel slots selected the same two peers | 4 → 6 different lanes in two three-lane batches, with the same six lane checks. Five replacement and stale-write cases pass. | test_accept_batch. Revert 4f0247dd9d, 2510961ace, 2dfe6a029b in order. |
| Repeated Factory inventory | On 11,066 real entries with brief contents, sessions, costs and train stubbed, 12 frames used 36 → 12 listings. Median CPU fell 118.475 → 36.49 ms (69.2%). | test_factory_agent.ReportShape. Revert 2dbaec46a5. |
| Duplicate failure capture and unnecessary clean poll reads | 11 → 3 captures on a duplicate stream. Clean scan brief reads fell 1 → 0. | test_pr_train. Revert aed8b1232c. |
| Closure hint obscured a correctable refusal | Across 218 historical refusals, 94 carried a usage hint. The parser recognized 0 → 5 eligible refusals. Four still matched the saved brief hash. | LeftoverBackoff and test_close_gates. Revert d9445c957f and b5a6fba494. |
| Wrong duplicate labels | Replay of 629 positives found 386 (61.4%) assigned to a review ID. All 386 now point at the named match. Exclude 14 ambiguous rows. | test_steward_labels. Revert f5ab0cf25c. |
| The exam rewarded constant predictions | 492 training examples and 123 held out all had the same label. Both scores were 100%. Now unscored with 123 timed predictions retained. | test_steward_exam and test_steward_whole. Revert 97295d4d51. No weights were updated. |
| A known intermittent combined failure blamed T-0002 despite a passing isolated run | The disputed lane now waits for isolation evidence. A reproduced failure still blocks. | test_train_flaky and test_flaky_queue. Revert 4f07376ffb then eb66fffa2f and 1f0e0652f8. |

### Verification boundary

Pinned private runs in the sibling checkout's .fm-scratch include 633 tests in 115 classes on 208bd6bfd0 (180.2 s, native1920), 1,564 in 266 on 2b3a322778 (314.6 s, native1930) and 541 in 61 on 2dbaec46a5 (293.5 s, native1933). Counts overlap. The earlier express timeout did not reproduce in 20 no-retry runs on 87fab2ab23 or another on 4f07376ffb. No timeout was increased. DECISIONS.md lists additional fixes and per-commit rollback.

The ten external prerequisites of the circular group referenced 3,180 methods. Deduplication retained 2,053 different methods (1,127 fewer executions). The 274-class selection took 350.4 seconds. Five classes rejected root-owned scratch ancestors obscured by the private user namespace. All 74 tests in those classes passed in 21.8 seconds with the standard fence's ownership information. This is a split result. No task earned a full pass. The long uncached run started on 4a59b107a8 and cannot validate newer changes.

## Local build 5d2e2d0a02 · December 17 at 09:18 UTC

**One reviewed merge reached the local build.** T-14393 is merge 03c3dab8c8 with the original reviewed commit fe601198b7 as second parent. The 09:18 inventory finds **201 unmerged task branches**. Of 156 bound to open briefs, 73 lack a return, 10 have stale returns, 21 have current returns without acceptance, 51 have a change request and one has a mismatched acceptance. Another 28 fall outside the open index and 17 lack a matching branch binding. T-14359 lacks a matching return. T-14367 and T-6936 still carry change requests. No remaining tip has all three matching markers without a change request. No managed repository or remote was changed.

There are **1,343 pending post-merge records** across 1,244 tasks and 1,322 different trees. All passed the preliminary ancestor and revert screen. The 1,300 suite-only records and 43 records with six additional checks each are still pending. No complete strict pass qualifies among 42 older entries. One record retains a shape-check hold. The 3,720 open briefs and 942 visible captures overlap this work. The scheduler stayed paused. A scoped state check found zero issues and 341 earlier backup hashes verified. No task was closed by the hand merge.

| Rolling 24-hour Sampo measurements | Dec 14 at 23:30 | Dec 17 at 09:18 |
|---|---:|---:|
| Verified closures / all closures | 10 / 37 | 8 / 11 |
| Tool step p50 / p95, ms | 111 / 96,773 | 62 / 38,676 |
| Attributed tokens per closure | 7,097,751 | 34,994,847 |
| Attributed tokens per verified closure | 26,261,679 | 48,117,915 |
| Failed timed steps | 294/38,769 (0.76%) | 75/5,910 (1.27%) |
| Readmissions / session results | 54/121 (44.6%) | 16/38 (42.1%) |
| Distinct stalled tasks | 11 | 1 |

The 09:18 window still contains the earlier workload. It is unchanged from 08:40 for all these fields. All eight verified closures came from earlier work and none of 28 fresh starts finished. There is no post-restart throughput or quality result. In particular the data do not support 500 verified tasks per day or a lower total token bill. The retained snapshots are .fm-scratch/flow1849.json and flow1907.json under the sibling sampo-flow checkout.

### Measured engineering changes

| Change | Evidence and observed effect | Rollback on a repair branch |
|---|---|---|
| Review and test-marker recovery | Count ten marker paths instead of two, including when a parent exits. A shared marker created by another process can still cause a false alarm. | Revert -m 1 03c3dab8c8 and reconcile the T-14393 receipt. |
| Right-size test jobs and keep expensive setup together | 17,837 → 8,129 jobs on the same 34,959 test IDs (54.4% fewer). Two matched runs of 53 tests averaged 43.8 → 36.15 s wall and 88.45 → 74.9 s CPU. Three shared inventories alone took 49.9 → 13.5 s. The samples overlap. | Revert 6b506efb6e then 5f4059e451. |
| Stop polling and detached-check errors | Detect CPU-consuming polling. Require the exact background receipt and limit waits to three. Missing receipts remain pending. | Revert cb484bb21a and f577db83c1 separately. |
| Recover missing close notes | 0/4 → 4/4 Sampo history lookups on T-6846, T-8434, T-7833 and T-6620. No changes to those tasks or the original T-9846 lane. | Revert d3790e051e then e112d1067e. |
| Deduplicate shared retries and correct train measurements | Six shared timeouts → three. Invalid timing rows no longer inflate the numerator or crash the metric. A seven-day sample had 26 recorded lanes over 19.82 train hours. Interpreter option detection no longer inspects arguments after a module. | Revert eff48252cd, 92f9b36343 or 02e66ede98 respectively. |
| Review changes at admission, during scheduling and on final recovery | Two stale green reproductions now pass. Unresolved high-risk findings still block. A live ref count now separates mismatched approvals from open work. | Revert 5724421060, 26504d7da6, bbaec0b68a and 339c0f8760 as applicable. |
| Native tests and doctor | Fixed the unrelated Agent fixture racing the command guard index. Twelve missing screenshot registrations now pass inventory. Old captures can still warn. | Revert 2d182b0f69 or e80907c95d. |
| Clean checkout recovery and cold caches | 20 pairs on 22,746 files, recovery median 97.1 → 14.5 ms, p95 104.3 → 16.6 ms. Three disposable syncs removed. A newly cloned index can still cost 175 ms until Git refreshes it. Idle starts avoid service and publishing imports. | Revert 769c7e4987, 98cf8cede1 and 16cf274551. |
| Card ranking and lookup | Calibration median CPU 71.9 → 12.0 ms with all 221 probes preserved. Prompt cold p95 139.67 → 102.57 ms, warm 78.14 → 87.44 ms. All 1,949 phrase mappings agreed. A change in offer holds now requires one file scan instead of three. | Revert 2ebb01ead5, 2a8e5b4b9a, 502840c40f and 3f8d29fbb6 in that order. |

Each reversal needs its regression checks and a fresh combined run. Do not reset pending or completed tasks from Git ancestry alone.

### Verification and remaining milestones

* 98cf8cede1 passed 2,508 tests in 366.2 s on four workers. It still launched 42,911 Git processes. 2a8e5b4b9a passed 549 tests in 92.8 s. Final code 2ebb01ead5 passed 1,571 tests in 153.1 s, including the T-14393 criteria. The sets overlap. The reporting and private-term checks passed 72 tests. The isolated evidence directories are listed in .fm-scratch/native1871.path, native1883.path and native1898.path.
* On the same normal /tmp setup, 20-run session-start p95 fell from 154.1 ms on 2a8e5b4b9a to 139.9 ms on 2ebb01ead5. Prompt p95 went from 73.5 to 81.9 ms. All 16 final rows passed. The earlier disk-backed, pinned-core results of 407.8 and 171.7 ms used a different setup and cannot be attributed solely to code. A cold bytecode cache and a freshly cloned Git index remain risks.
* The six project checks passed in private runs on the final code. Doctor reported 86 passes, 14 warnings and no failures after mounting the actual two context files read-only inside the offline environment. The empty private home alone had failed two checks. Installation passed 17/17, UI 282 tests, workflow lint two files and replay 131 labeled cases without drift. No real command corpus was available in that run. These are diagnostic runs, not post-merge credits. T-11020's separate local infrastructure check went from 3/4 to 4/4 with actionlint. Its current branch e9bd51cf8c points at a T-9675 commit, not the reconciled 8d68a8abe8. Do not change the branch to manufacture an identity match.
* Next ship a complete uncached verification of the pinned build with strictly matched receipts. Then prove fresh work through closure with restart and conflict cases. Finally compare per-verified-task cost and correctness on identical local and stronger-model tasks over an unattended day. See docs/ROADMAP.md.

## Local landing at c5783cdad4 · December 17 at 08:19 UTC

T-10281 reached local foreman/build in 03e213d1e0 with the original workspace preserved. Direct Git inventory now finds 202 unmerged task refs, 157 bound to open briefs. Four bound tips match recorded acceptance. Each conflicts with the build and contains interrupted work. The status check found 1,342 pending verification records and none running. A total of 1,300 owe the suite alone. The other 42 carry 252 references to six distinct additional commands. No standing strict suite proof was found. The earlier 08:14 table predates this merge.

A scoped Sampo state check found zero remaining issues after backing up and removing a single stale wakeup marker. The 341 earlier backup hashes verified. Seventy reporting, queue and private-term tests passed. The scheduler remains paused. There was no external publication or new daily throughput claim.

## December 17 UTC · Independent lanes and shared checks

Local build df0e0fc753 includes the reviewed repairs T-12606, T-6724 and T-14597. Combined code 82a661b7f5 adds T-10281 and the changes below. Its isolated run passed 616 tests in 200.2 seconds with four workers, using 749.1 CPU seconds. It still launched 41,065 Git processes. The original T-10281 command passed both selected cases separately. The two native hook replay failures in earlier candidates no longer reproduced. The broad pipeline run of 2,524 tests below was on an earlier tree. These samples overlap and cannot stand in for a fresh full-suite pass.

| Change | Observed result | Rollback on a branch |
|---|---|---|
| A failed conflict lookup blocks only that lane | Two original scenarios stopped the train. Each now lands the other lane. A fatal Git read is covered too. One lookup per failed tip during the attempt, down from three in the first resolution. | git revert -m 1 03e213d1e0 and reconcile the receipt |
| Review command parsing | All 23 affected lookups clear. Missing commands still stop the review. | Revert 58c444184b |
| Incomplete suite handling | A runner deadline with unrun jobs refuses the merge without an assertion retry or a red receipt. | Revert 6d56f66596 |
| Test resource use | The isolated 34-test hook comparison used 35.8 CPU seconds versus 38.2, with zero checkout writes. The first cache approach was reverted. | Revert 2fbd6c00ab for the cache and 20367f5b90 for the test log reader |
| Native replay fixture | Three regressions cover stamp changes, a true guard refusal and a two-row clock boundary. | Revert 0390b7b597 then e15a289947 |
| Queue reporting | The new pending_checks field counts repeated commands and malformed records independently. | Revert cb0229055a |

T-11020 advanced from planned to verifying through the native finish path. The backlog still requires a qualifying full pass and a matching integration record. The historical hand reconciliation does not match the configured merge identity. The task is excluded from verified closures. Sampo's workflow checker passed two files, while the independent actionlint check was unavailable.

The next three milestones are to establish a whole-suite pass with the six project checks, close new intake through an interruption and measure model routing and concurrency on matched tasks. The scheduler remains paused at the operator's request. The measurements below do not demonstrate unattended operation, 500 daily closures or frontier-level quality.

## Rolling day ending December 17 at 08:14 UTC

| Sampo self-build | Dec 14 to 23:30 UTC | Dec 17 to 08:14 UTC |
|---|---:|---:|
| Distinct verified closures | 10 | 8 |
| Distinct closures | 37 | 11 |
| Tool step p50 / p95 in ms | 111 / 96,773 | 62 / 38,676 |
| Project tokens per closure | 7,097,751 | 34,994,847 |
| Project tokens per verified closure | 26,261,679 | 48,117,915 |
| Errors / timed steps | 294 / 38,769 (0.76%) | 75 / 5,910 (1.27%) |
| Readmissions / session results | 54 / 121 (44.6%) | 16 / 38 (42.1%) |
| Distinct stalled tasks | 11 | 1 |

These overlapping measurements are unchanged since 07:27. Eight verified closures came from older work. None of 28 tasks launched during the day closed in that window. Relative to December 14, p95 fell 60% and verified output fell 20%. The smaller sample, changed task mix and scheduler hold preclude a causal claim. Readmissions are a retry proxy. The token total includes cache reads and failed work. Thirteen rows lack prices and 23 lack token counts. Of 1,097 recorded test runs, 347 were unsuccessful and consumed 80.82% of recorded test CPU. Diagnostic runs are included.

At df0e0fc753 the open index had 3,720 entries including 942 visible captures. Sampo's merge cache counted 169 tips ahead, 98 clean, zero clean with matching acceptance. Git separately found 203 unmerged task refs including 28 outside the open index and 17 without a matching lane binding. Of 158 bound refs, five matched acceptance and all five conflicted with trunk. A matching tip alone does not establish eligibility.

The queue held 1,341 pending post-merge records across 1,242 tasks and 1,320 trees. There were 1,300 suite-only records and 41 with identical six-command lists. No running record was found. All 1,341 commits were in the build history and the bulk revert scan flagged none by ID. The 42 historical suite entries supplied zero qualifying strict passes. A new check is still required.

Reproduce the window with `python3 scripts/sampo_flow.py --start 2026-12-16T08:14:00Z --end 2026-12-17T08:14:00Z --steps --tests --trees --contracts --inbox --batches`. The inventory fields sample live state. The reporting code was cb0229055a. The independent branch inventory changed cache keys during collection, so recheck live refs before acting.

## Integrated checks on 818bef7fdd

The isolated 15-module pipeline run passed 2,524 tests in 304.6 seconds with four workers and consumed 862.3 CPU seconds. It spawned 64,543 Git processes, so Git overhead remains material. The exact ten-class repository check passed 73 tests in 42.2 seconds with two workers. The independent combined suite passed 260 tests in 241.923 seconds, including the previously failing write inventory. Another 69 reporting, queue and private-term checks passed. These sets overlap. No live approval was manufactured. Full post-merge verification, native task closures and an unattended throughput demonstration remain separate obligations.

## December 17 UTC · Evidence for the local integration candidate

### Rolling day ending December 17 at 07:27 UTC

| Sampo self-build | Dec 14 to 23:30 UTC | Dec 17 to 07:27 UTC |
|---|---:|---:|
| Distinct verified closures | 10 | 8 |
| Distinct closures | 37 | 11 |
| Timed tool steps p50 / p95 in ms | 111 / 96,773 | 62 / 38,676 |
| Project tokens per closure | 7,097,751 | 34,994,847 |
| Project tokens per verified closure | 26,261,679 | 48,117,915 |
| Errors / timed steps | 294 / 38,769 (0.76%) | 75 / 5,910 (1.27%) |
| Readmissions / session results | 54 / 121 (44.6%) | 16 / 38 (42.1%) |
| Distinct stalled tasks | 11 | 1 |

The median step fell 44% and p95 fell 60%. Verified throughput fell 20%, tokens per verified closure rose 83% and the error rate rose 0.51 percentage points. The readmission ratio is a retry proxy. The task mix and scheduler hold differ. None of the 28 new starts closed. All eight verified closures came from earlier work. The later day includes 384,943,321 project tokens, 350,601,479 cache reads and $41.00 of priced usage. There were 23 missing token counts and 13 unpriced rows. This does not establish a cost saving or a 500-per-day rate.

At the snapshot, local build 23d2fb39a1 had 3,720 open tasks, including 942 visible captures and 49 tasks with repeated criteria. Of 172 cached branches ahead, Git considered 101 clean. Those included 70 without a return, 13 stale returns, 15 current returns, two reviewed and one without a brief. None had a clean accepted tip. Another 1,338 pending post-merge records represented 1,239 distinct task IDs and 1,317 distinct trees. These counts overlap. The independent inventory found 573 open lanes with an ancestor tip and only one missing. Its cache key changed during collection. History is a lead for investigation, never sufficient evidence for closing a task.

Of 1,085 recorded test runs, 342 were unsuccessful. Those took 197,000 of 240,974 CPU seconds (81.75%). The sample includes diagnostic runs. Reproduce the time window with `python3 scripts/sampo_flow.py --start 2026-12-16T07:27:00Z --end 2026-12-17T07:27:00Z --steps --tests --trees --contracts --inbox --batches`. Run `python3 scripts/sampo_reconcile.py` for the separate current inventory. Live counters change after the snapshot.

### Measured changes and rollback

Use a repair branch for each reversal and rerun its checks before integration. For a merge, use git revert -m 1 with the listed hash. Reconcile its verification receipt without changing its historical reviews.

| Local change | Measurement and remaining risk | Undo |
|---|---|---|
| Correct fixture ownership and repeated-failure tracking | 14 native installer tests passed. A 406-test replay yielded nine failed jobs then four on retry, but only one named method repeated. The strict gate still requires the whole suite. | Revert e05509066e and 14fcc619fa separately. |
| T-11518 address pinning and T-14295 station history | 57 address checks with simulated transport. The history replay median fell from 106.33 to 13.35 ms over seven runs, reading 5,900 of 41,900 rows. The combined run passed 184 checks. | Revert merges 7ff2bbb07b and 5e804d0dca. |
| T-13662 pane refresh | Five lane criteria, 282 plugin checks and 260 Python tests. The renderer comparison fell from 43.91 to 1.88 ms for the benchmark with 50 matching busy frames. Archived screenshots are insufficient evidence for a current attached terminal. | Revert merges e0104770bc, ac5ce48553 and f934d351ec in that order. |
| T-12606 recovery | All four criteria passed on b946a95f41. The live-tip replay left 21 of 59 escalation candidates after removing 38 integrated tips. No paid calls were made for this experiment. | Revert merge 7d95b5f924. |
| T-6724 hook job matching | 985 tests and 796 recorded hook calls without a crash. Anonymous IDs are ignored. Numeric and text zero still match. 281 combined tests included the post-merge checks for T-5083. | Revert merge cfd59b85d1. |
| File ownership and affected tests | Same 1,228 file owners, 689 Git queries down to five and 1.841 to 0.212 seconds. Line lookup over 12,413 changed lines dropped from 6.65 to 1.70 CPU seconds with matching symbol sets. Three scans became one in a train. Actual overlapping landed files remain in scope. | Revert merge 7f7f7ea26c. See DECISIONS.md for the four individual reversals. |
| T-14555 cleanup verdicts | Two sealed-file changes avoided. The new test checks four inert examples. Its original literal criterion remains unmet. | Revert merge df8df22f0d. |
| Already-true proof | For T-11020 the older code attempted 857 Git calls in 9.17 and 9.19 seconds. Replaying the original unchecked criteria on the final classifier took 35 calls and 2.23 and 1.93 seconds. It correctly declines automatic proof. Static analysis still cannot judge assertion quality. | Revert 6d3511215f then merge 10e9931b43. |
| Historical hunk proof | The live automatic check ran out of budget with 1,907 of 1,910 mutations unrun. The isolated credited repair on 818bef7fdd proved both of its actual hunks. This experiment leaves full verification due. | Revert merge 48b4311bf2. |
| T-14597 interruption and launcher ownership | The 15-module run on 7bcb693f9b passed 2,522 tests in 298.4 seconds. The candidate initially exceeded the write inventory by one. The correction binds the journal to the resolved project. | Revert 818bef7fdd then merge 345e6a6cd5. Revert 7995afb41a separately for the fixture readers. |

### Next three milestones

1. Establish a current full pass, run each distinct outstanding project check and measure how many pending trees the result legitimately covers.
2. Move new intake through a verified close and repeat with a pair of disjoint tasks, including a forced interruption.
3. Compare matched models, review outcomes and builder counts on verified throughput and cost. Run unattended with a measured baseline before claiming daily capacity.

## December 17 UTC · Local integration through 8faf701719

The recovery branch reached foreman/build. T-14596 was hand merged at d85876237f after its original criteria and independent reviews. The published revision includes separate follow-ups. The observed post-merge state at 06:25 was 1,335 pending and none running. The task still has no automatic acceptance. The two external engineering assessments do not count as pilot signatures. The 06:09 table below predates this landing.

| Outcome | Evidence | How to roll back on a branch |
|---|---|---|
| Detect a masked plugin failure and a run with zero tests | Replaying 10 failures with a simulated exit 0 changed from accepted to rejected. The actual nonzero exit was already rejected. | Revert 990ec77786 after 10fbab573c. |
| Show the first failed plugin case in the step, preserve its assertion, list other failing names | Five focused gate checks passed. The previous step kept only totals. | Revert 10fbab573c. |
| Bound the search for a missing file in failed commands | Same 130,319-character failure report, 9.5582 to 0.0051 CPU seconds in run_result. One replay, about 99.95% less CPU in that function. | Revert 3f7db561b8. |
| Reach Python compatibility tests from TypeScript | One of the three relevant suites selected before, three after. The map test also stopped leaving two file handles open. | Revert 1e4626e4aa then 1b611abd8a. |
| Restore the guard inventories and drill isolation | Two identical failures at 952b6d54b3 and 1b611abd8a. The minimal integrated tree passed 116 tests, including those two guards. | Revert 8faf701719, 74898976ef and 9982c3643e, then use git revert -m 1 d85876237f. Reconcile dependent verification records. |
| Pin six reviewed write sites, retain a remedy for oversized reports and reject ambiguous drill requests | 183 isolated checks on 8faf701719 passed. The task's native runs passed 131 and 73 tests with two workers in 123.4 and 65.5 seconds respectively. Doctor reported 65 passes, 35 warnings and zero failures. The local private-term scan passed separately. | Revert the three follow-ups above in reverse order. |
| Repair Sampo state | Project-specific doctor.fsck went from 343 findings to zero. Preserved all 808 complete journal entries and both orphaned checkouts. Replaced 3,701 missing files and removed 339 dead PID markers. | See the project backup and restore conditions in DECISIONS.md. |

The 115-test diagnostic on 1b611abd8a had two inherited failures and one skip because the temporary home lacked the local private terms. Both assertions reproduced on 952b6d54b3. The 112 focused tests on 1e4626e4aa and the later integrated runs cover overlapping sets. The two Astra readers checked the original guard change separately from the follow-ups. The safety reader ran 23 checks and found no new blocker. The edge reader reproduced two earlier defects, now covered by tests. The independent review is documented in DECISIONS.md. The ordinary post-merge suite, native review and full closure proof remain outstanding.

### Other returned work

* T-13662 at 6aed00c446 passed all five live criteria on 909638b20f32. The plugin went from 266 passes and 10 failures to 277 tests with no failures in 31.39 seconds. The extra case exercises a simultaneous map and band draw. The other checks included 165 UI tests, two shape runs and the existing screenshot file check. Its presence alone does not establish visual quality. The branch still needs independent review. The per-commit reversal order is in DECISIONS.md.
* T-12606 at 38a29d4847 passed 19, 5, 12 and 1,079 tests in its four live runs. The last took 470.2 seconds. Keep the cause-of-escape lesson at close. To undo its latest two changes, revert 38a29d4847 then 54df601b5c on the lane.
* The private five-branch tree a66dba10e3 passed 188 checks in 227.592 seconds. Its predecessor failed two of 181 checks despite the UI's listed criteria passing. The merge rehearsal exercised T-14596, T-12606, T-13662, T-14295 and T-11518. It does not cover the later drill, digest and inventory additions. Rebuild from current heads before each landing. No approval or verification was imported from that rehearsal.

### Next three releases

1. Pin the current revision, run the full verification suite, and reconcile only the records actually covered. Track missed or refused reads by lens, including the two missing T-14596 pilot verdicts. Keep the release gate closed until the required evidence exists.
2. Take a new owned task from intake to verified completion. Use the changed-file map, the real plugin gate and grouped checks. Resolve the recorded dependency cycle with final verification for every host. Repeat cleanly unattended.
3. Compare one and two builders on matched tasks, models and checks. Report verified tasks per dollar and per CPU hour, then repeat over a full day. The new recovery checks do not demonstrate model parity or 500 verified closures in a day.

## Rolling day ending December 17 at 06:09 UTC

| Sampo self-build | December 14 to 23:30 UTC | December 17 to 06:09 UTC |
|---|---:|---:|
| Distinct verified closures | 10 | 8 |
| All distinct closures | 37 | 11 |
| Timed tool steps p50 / p95 in ms | 111 / 96,773 | 63 / 38,844 |
| Recorded project tokens per closure | 7,097,751 | 34,994,847 |
| Recorded project tokens per verified closure | 26,261,679 | 48,117,915 |
| Errors / steps | 294 / 38,769 (0.76%) | 75 / 5,888 (1.27%) |
| Readmissions / session results | 54 / 121 (44.6%) | 16 / 38 (42.1%) |
| Distinct stalls | 11 | 1 |

The median fell 43.2% and p95 fell 59.9%. Verified closures fell 20%. Recorded tokens per verified closure rose 83.2%. The two windows include different work and a scheduler hold. The 28 distinct launches in the later window contributed zero verified closures. All eight verified tasks started earlier. A readmission is a retry proxy. Command failures, task failures and re-admissions have different denominators.

The ledger counted 384,943,321 tokens including 350,601,479 cache reads and $41.00 of priced work. There were 23 rows without token counts and 13 unpriced rows. Of 1,051 test runs, 334 were unsuccessful. Those consumed 189,828.85 of 229,387.53 CPU seconds (82.75%). The estimate includes diagnostics and historical comparisons. No measured reduction in daily cost or evidence of 500 verified tasks per day.

A separate live snapshot found 3,719 open records including 941 visible captures. The cache at 952b6d54b3 showed 175 ahead and 104 clean. Of the latter, 69 had no return, 13 a stale one, 19 a return, two a review and one no matching brief. None had a cached acceptance for the clean tip. There were 1,333 pending post-merge records for 1,312 trees plus one running record. The second scan observed T-1231 and T-14587 move. Recheck owners before acting. These counts overlap.

```sh
python3 scripts/sampo_flow.py --start 2026-12-16T06:09:00Z --end 2026-12-17T06:09:00Z --steps --tests --trees --contracts --inbox --batches
python3 scripts/sampo_reconcile.py
```

## December 17 UTC · Failure recovery after 717bc0195d

The preceding recovery set reached local foreman/build at 717bc0195d after 315 checks passed. The next two changes at eb1806da63 passed 190 runner, train and affected-test checks in 124.536 seconds. The queue diagnostic passed all 24 tests. The groups include repeated tests and must not be added to a task count.

Three large daily run records had 187 failing class occurrences and only 95 named class occurrences across their respective displays. Multiple methods and subcases of one class shared the 60-example cap. The old records remain incomplete. In a new single-worker control with 75 deliberately failing classes, the runner retained 60 detailed examples while the train and queue reader each recovered all 75 identifiers in the resulting record. The run took 5.3 seconds. The comparison still rejected incomplete proof.

Use `scripts/sampo_queue_checks.py --failed-log` with a completed indexed run record and the original task selection in an isolated checkout. The diagnostic can only narrow the tests rediscovered for those tasks. No findings, ownership, audit marks or task states are changed. To roll back on a repair branch, revert eb1806da63 before 4aba9d6acb. Rerun test_sampo_queue_checks, test_run_record, test_train.LiveGateBaseRedGrows and the affected-test checks. The throughput window and next three milestones below remain the latest measured comparison and plan.

## Rolling day ending December 17 at 05:36 UTC

| Sampo self-build | December 14 to 23:30 UTC | December 17 to 05:36 UTC |
|---|---:|---:|
| Distinct verified closures | 10 | 8 |
| All distinct closures | 37 | 11 |
| Timed tool steps p50 / p95 in ms | 111 / 96,773 | 64 / 38,946 |
| Recorded project tokens per closure | 7,097,751 | 34,615,348 |
| Recorded project tokens per verified closure | 26,261,679 | 47,596,104 |
| Errors / steps | 294 / 38,769 (0.76%) | 75 / 5,838 (1.28%) |
| Readmissions / session results | 54 / 121 (44.6%) | 16 / 38 (42.1%) |
| Distinct stalls | 11 | 1 |

The median improved 42.3% and p95 improved 59.8%. Verified output fell 20% and recorded tokens per verified result rose 81.2%. The readmission proxy fell 2.5 percentage points and the error rate rose 0.53 points. This is a comparison of different mixes of work with a held scheduler and multiple releases. It cannot establish the effect of any one repair. Of 28 distinct tasks started, zero reached verified closure in the same window. All eight verified closures belonged to earlier starts. Two further closures later met a refusal and one had weak evidence.

The project recorded 380,768,833 tokens including 347,138,587 cache reads. The 200 reviews account for 143,061,859 tokens. Reported spend was $39.97 with 13 unpriced rows and 23 missing token counts. The 333 unsuccessful test runs out of 1,042 consumed 188,715.94 of 225,110.51 CPU seconds, or 83.83%. This includes intentional negative controls. The data show 143 missing-reader attempts, 92 associated escalations and 226 unmerged-cap events.

The inventory taken just after this window had 3,715 open tasks, including 937 visible captures. The 1,334 pending verification records cover 1,235 tasks and 1,313 distinct trees. One more was running. The cache at e5acfed0ba had 175 branches ahead, 104 marked clean. Of the clean ones, 69 lacked a return, 14 had a stale return, 18 had returned, two were reviewed and one had no brief. No clean branch had current acceptance in this cache. Reconciliation observed moving inputs. Check the actual branch and worktree before use. The cycle analysis still finds 35 waiting units involving 33 batches and 228 members. These inventories overlap.

```sh
python3 scripts/sampo_flow.py --start 2026-12-16T05:36:00Z --end 2026-12-17T05:36:00Z --steps --tests --trees --contracts --inbox --batches
python3 scripts/sampo_reconcile.py
```

### What shipped on the local integration branch

T-14578 passed a fresh review and merged at 8c79a340d9. T-10056 merged at e5acfed0ba. Its batch waits no longer look like command errors in the turn ledger. Revert either merge with git revert -m 1 on a repair branch. Preserve the separate verification records.

The recovery code was tested at 6008b93922, including T-10056. All 315 targeted tests passed in 170.939 s in a separate checkout with no network or external model access. An earlier 270 passed on c8192267b1. These groups overlap. Use a repair branch and revert the listed commits in reverse dependency order. Repeat the associated checks before merging a rollback.

| Change and rollback revisions | What was checked |
|---|---|
| 979ea9c0a5 | A resolved failure stops speculative runs on later bases while the candidate still runs the whole selection. A fresh failure still gets a comparison. The second speculative selection fell from two to one in the regression. The 43 train checks also cover a cut run. |
| 61c427982a, ae8b0773b3 | A builder can use one idle reserve after a single continuous wait. Small priority jobs keep precedence. The slot and CPU checks passed. The two real pre-fix waits were 376.1 and 402.2 s. Live savings are unmeasured. |
| 3215aab734 | Repeated cleanup dispatches fell from 13 to zero in the 13-lane fixture. All 13 warnings remained. Median time in two runs each fell from 0.304 to 0.180 s. The default branch lag still needs reconciliation. |
| 84b91c6966, ab05277aaa | The same four security holds remained after avoiding 65,322,001 bytes of patch output. The four decisions together took 5,567 then 255 ms in one replay. A rejected revision now states why it cannot enter the train. |
| f2e0fe8263 | The key-bearing model request keeps its checked destination through retries. Five initial failures were covered by the model and endpoint checks. Proxy-only installations may need a separate transport. No real key or paid call was used in the tests. |
| 79872e5694, 98dee99276, 660958ff44, 77341aaf81 | Outside-project inspection leaves the existing meter unchanged. The tests also exercise an isolated home and the requested usage window. |
| 3e2b396c9e, 9bfb6962b7, 1ea3380894, 219bdb1ad8, 515a9f471b | Check the three required scans and hard pause ownership. Keep simulated timer sleeps separate from Git polling. Both trains have to start before either can finish. A failed parent requires a new clean-base run. |

In the T-10056 land, records ending 3627314.json and 3628897.json show 1,804.19 and 1,132.57 CPU seconds on the candidate and speculative comparison. Four of eight speculative modules failed on the candidate. The base ran out of time. The new scheduling rule would retire four resolved candidates from this selection for the next train, subject to intervening failures. The recorded CPU total is not a saving.

### What remains open

The full historical run 01797481905158948926-963436-w51408462.json counted 34,591 tests and 75 failures, retaining only 60 examples. Direct replay at 3eceb5dc4d reported 25 failures across 17 distinct methods including nine subcases of one method. All 17 passed in 130.915 s on b592a21ed1, a private rehearsal including the still-unapproved T-14596. That result cannot certify the live build or stand in for the missing review. A complete clean suite remains outstanding.

The separate 200-task, two-worker scripted exercise passed in 426.833 s with no unmatched tasks, stalls or retries. See docs/BASELINE.md for the invocation. Neither 500 verified tasks per day nor model parity has been demonstrated. The next three milestones are complete verification on a fixed build, verified delivery from new intake and matched quality and cost measurement. See docs/ROADMAP.md for their release criteria.

## Rolling day ending December 17 at 05:02 UTC

| Sampo self-build | December 14 to 23:30 UTC | December 17 to 05:02 UTC |
|---|---:|---:|
| Distinct verified closures | 10 | 8 |
| All distinct closures | 37 | 11 |
| Timed tool steps p50 / p95 in ms | 111 / 96,773 | 64 / 38,946 |
| Recorded project tokens per closure | 7,097,751 | 33,643,557 |
| Recorded project tokens per verified closure | 26,261,679 | 46,259,891 |
| Errors / steps | 294 / 38,769 (0.76%) | 75 / 5,827 (1.29%) |
| Readmissions / session results | 54 / 121 (44.6%) | 16 / 38 (42.1%) |
| Distinct stalls | 11 | 1 |

Median and p95 tool time fell 42.3% and 59.8%. Verified output fell 20%, tokens per verified result rose 76.1%, and errors rose 0.53 percentage points. Readmissions are a retry proxy. None of 28 distinct tasks started in 37 launches reached a verified close during this window. The eight verified closes came from older work. Two further closes had later refusals and one had weak evidence. A measured 500 per day requires 62.5 times this delivery rate. These are different workloads with overlapping repair windows and a scheduler pause, not a controlled estimate of the latest code's effect.

Of 370,079,128 recorded tokens, 338,226,694 were cache reads. Reviews account for 132,372,154 tokens in 189 runs. Recorded cost was $37.25 with 13 unpriced rows and 23 rows missing token counts. Of 1,009 test runs, 325 unsuccessful runs consumed 181,002 of 214,625 CPU seconds (84.33%). Deliberate negative controls are included. The verifier had 1,331 pending records for 1,232 tasks on 1,310 distinct trees plus one running. There were 221 unmerged-cap events, 124 missing-reader attempts and 84 associated escalations.

The live snapshot had 3,714 open tasks and 936 visible inbox captures that overlap them. Of 178 cached branches ahead of the build, 107 were clean in that snapshot. Of these, 69 lacked a return, 14 had a stale return, 21 had returned, two had a review and one lacked a brief. The cache showed zero clean accepted candidates. These numbers cannot establish how many branches are currently eligible to merge. The event window is fixed while the inventories are live.

```sh
python3 scripts/sampo_flow.py --start 2026-12-16T05:02:00Z --end 2026-12-17T05:02:00Z --steps --tests --trees --contracts --inbox --batches
```

### What blocked the train

At 04:31 UTC Sampo began a three-branch merge on 7f0c0e7c7c. In the local run archive, 01797483113317664230-1521547.json records 335 modules, 9,062 tests, 853 seconds and 4,679.17 CPU seconds. Ten classes failed. The fresh comparison 01797483253229131148-2053366.json ran 528 tests in 138.9 seconds and reproduced nine failures on trunk. A single changed trigger test in T-14580 disagreed with the started-only precision rule. Isolated probes identified it, so T-14581 and T-14583 landed at a223e3efb5 and 6fce01de18. The corrected T-14580 received fresh acceptance at c3590189ab and landed at 45b048c553. All three require post-merge verification.

The second candidate, T-14295, changed three files. Run 01797483978418612437-2295726.json selected 331 modules, ran 5,488 tests, reused 2,989 and spent 384.8 seconds and 3,183.22 CPU seconds. Eight failures were inherited. Its concurrent dashboard test dropped the new keyword, so the train parked it at 05:08:37. A selector replay without text edges found 310 standing modules, 293 selected only by that rule. Seven planning scenarios now have explicit links. The same 45b048c553 map with the two test trees yielded 310 then 303 standing modules. Other signals can still select those modules. Neither the workload change nor the cache savings measure the new preflight's speed.

### Changes, checks and rollback

On a new branch use git revert with the individual revision in the first column, newest first for overlapping changes. Recheck the named suites and merge only when green. For an actual integration merge use git revert -m 1 on that merge. Keep ledger evidence and user data.

| Revision | Finding and check |
|---|---|
| 82b30aee26 | Concurrent replay pools multiplied their caps. The simulation dropped from 12 workers to at most four per process, preserving all 30 results. 151 tests passed. Other processes retain their own caps. |
| 6ec8a40161, 4bb2479212 | On a busy host, run the candidate before fresh probes of named failures. Identical selections per candidate fell from seven calls to five in a three-lane fixture. 106 and 22 checks passed. |
| 3b14d6d5ae, 058b2d2e15 | Before a wide default run, check changed tests and matching Python callers, at most four selected modules. Only a confirmed new failure can isolate a branch. The full selection still decides a successful merge. 54 then 73 tests passed. |
| be4802fea9 | An early green could hide a later failure on a repeated command. Retain ordered results and write one complete proof. In a fixture with simulated commands and persistence, 254 saves fell to one with all 254 receipts and overhead fell from 6.764 to 3.037 s. 24 tests passed. 49 open briefs had 1,223 duplicate criteria. |
| 2e7d9f6b7b, b2c60c0e51 | Bounded excerpts on eligible incomplete reads and a scope check before another review. Archived examples showed 17 of 17 cited call sites versus zero previously. 35 and 16 checks passed. No model effectiveness claim. |
| bcb7327967 | A builder waited 219.359 of 289.2 s in run 01797482990433534098-1846758.json. After 60 s a builder may take one idle local slot on sufficiently large pools. Memory, priority and the last reserve still apply. 14 checks passed. |
| a5ad9a569c, a71776ef83, 6a580b897e | Isolate inherited CPU controls, supply a local Git identity in the counter fixture and keep the outer test filter out of inventory discovery. 27 checks and three runner reproductions passed. |
| 839db4c905, cfd2232e9d | Give the capacity fixture an outstanding builder and preserve worker recovery history when serving one task. 23 checks passed. |
| 0ad8348ae4 | Preserve both lookup hints in bounded compaction notes. The 90-character reproduction failed before the fix and 17 checks passed after. The original intermittent loss was not reproduced in isolation. |
| eadf9439c8 | Forward all dashboard arguments and raise worker errors in the test. The failing two-reader test reproduced on the chart candidate. 45 checks on that combination and 30 on the older code passed. |
| 87fa8dcea1, e20c7b5b28 | Restore map headroom from 10,884 to 11,310 bytes and connect seven planner scenarios to their drivers. The original documentation test and all seven new link assertions failed first. 48 documentation and selection checks and 89 scenario checks passed. |

A private rehearsal at f738839fc2 passed 164 tests including all ten first-train failures. Two inventory fixes in that rehearsal still depend on T-14596, which requires security review. The separate 595-test run at 36a795c86e was green but did not include the concurrent dashboard test. Its later failure demonstrates why a subset cannot certify a branch. The 406-test and 257-test repair runs, the isolated tests above and all rehearsals overlap. They must not be added as distinct tests or counted as production completions.

The next three milestones are to verify the integrated build and settle only proven pending records, complete a new intake through verified closure in one window, and compare cost and throughput under matched model and concurrency settings. See docs/ROADMAP.md.

## Rolling day ending December 17 at 04:26 UTC

| Sampo metric | December 14 to 23:30 UTC | December 17 to 04:26 UTC |
|---|---:|---:|
| Verified closures | 10 | 8 |
| All distinct closures | 37 | 11 |
| Timed tool latency p50 / p95 in ms | 111 / 96,773 | 64 / 39,082 |
| Project tokens per closure | 7,097,751 | 32,119,888 |
| Project tokens per verified closure | 26,261,679 | 44,164,846 |
| Errors / steps | 294 / 38,769 (0.76%) | 75 / 5,752 (1.30%) |
| Readmissions / session results | 54 / 121 (44.6%) | 16 / 38 (42.1%) |
| Distinct stalled tasks | 11 | 1 |

The median fell 42.3% and p95 fell 59.6%. Readmissions, a retry proxy, fell 2.5 percentage points. Verified output fell 20% and tokens per verified task increased 68.2%. The workloads differ. The measured rate would need to increase 62.5 times to reach 500 verified tasks per day. Of the 11 closes, two had subsequent refusals and one lacked strong evidence. None of the 28 tasks started across 37 launches had a verified closure within this window.

The 353,318,771 total includes 324,670,786 cache reads. There were 23 rows missing token counts and 13 missing prices. The recorded $33.14 is incomplete. Review alone accounted for 116,201,780 tokens across 166 runs. Of 984 test runs, the 319 unsuccessful ones used 142,276 of 174,839 recorded CPU seconds (81.38%). Some failures are deliberate controls. The live queue snapshot included 1,329 pending records for 1,230 tasks across 1,308 trees plus one running record. Its 935 visible captures overlap with 3,713 open tasks. The cache still included the subsequently merged T-7010. It cannot establish the current merge count.

```sh
python3 scripts/sampo_flow.py --start 2026-12-16T04:26:00Z --end 2026-12-17T04:26:00Z --steps --tests --trees --contracts --inbox --batches
```

The time range limits the event measurements. Inventory and cache counts describe the collection time.

### Measured changes and rollback

| Revision | Outcome | Rollback on a repair branch |
|---|---|---|
| 8be347dedb, T-3924 | The first train landed on December 17 at 04:13:18 UTC after 1,748.1 seconds. The gate cost 1,742.2 seconds. The 579.11-second batch waited 220.4 seconds and the extra suite waited 409.6 of 699.02 seconds. Postmerge verification remains due. | Revert the merge with mainline 1. |
| 02206c1031, recovery integration | 253 tests ended in OK after 235.221 seconds. The shell failed after the test summary. See DECISIONS.md. | Revert the individual repairs in the earlier table to preserve the train. |
| f9626c1b3e, T-7010 | The friction review changes landed on the third train. The full check remains due. | Revert the merge with mainline 1. |
| 7f0c0e7c7c, T-14608 | Browser close succeeded after a previous timeout. The 513.1-second close passed both reversal checks, four run entries and two lenses. Linked suite deferred to the full gate. | Revert the changelog entry, fefc7f1d19, 605bbd0ee9 and 215bb47465. |
| fc9a9cbc85, bf91bff891, 22cc76bb01 and 7faac3a235 | 12 probe checks, two runs of 12 clock checks, six override checks and 11 home and tool checks passed. The original run 79f115495b990aa0 had 16 failures, including four missing exception reports and five timer failures. | Revert the affected test commit. |
| 4e83a53434 and 09ebd001ce | 63 focused and 118 combined checks passed, with overlap. A moving build fixture now invokes a full suite once instead of twice. Production timings remain unmeasured. | Revert 09ebd001ce then 4e83a53434. |
| d4fc57e92c | Both new tests failed before the fix. The fully deferred batch ran two unnecessary repository checks before and zero after. All 42 fast-land and live-push checks passed. | Revert d4fc57e92c. |
| 353f54467f | The advisory previously warned on a passing class selector but accepted an echo or failed command mentioning a file path. Four failures reproduced. All 34 linked advice, map and browser checks passed after the fix. | Revert 353f54467f. |

The 253-test group comprised test_fmpy, test_selfgate, test_hunks, test_close_one_view.Guard and TheView, test_train_live.Front, test_fmshot.Capture and InABrowser, test_lanes.DomSvgBoxExtraction, test_small_cards.ExamplesRendered, test_factory_web.ServedShot and the two new T-3924 methods in test_lane_train.Train.

### Returned work

T-12606 passed its four criteria on cd5212ac87 after the original check detected duplicate answers on a no-change recovery. T-11518 passed its two explicit selectors, 125 concern checks and 18 outbound inventory checks. Its intent review requested changes at 04:30:17. T-14295 passed 56 UI checks and precheck. The fourth train still held its adversary review. T-14578 passed 97 checks and its lane precheck. The combined rehearsal 4f96b7bc6a passed 103 checks. These results do not count as deliveries.

### Next three releases

1. Land a batch of newly accepted branches under a fresh gate, show each deferred lane in the train log and keep the unresolved security reviews visible.
2. Finish an uncached, pinned full verification and settle the matching backlog. Measure age, duplicate work, failed classes, and records retired per CPU hour.
3. Demonstrate verified output from new intake and measure complete cost per delivery in a sustained unattended trial. Compare the same assignments under both widths.

## December 17 UTC · Latest rolling day to 03:53

| Sampo outcome over 24 hours | December 14 to 23:30 UTC | December 17 to 03:53 UTC |
|---|---:|---:|
| Distinct verified closures | 10 | 7 |
| Distinct closures including weak ones | 37 | 9 |
| Timed tool step p50 / p95 in ms | 111 / 96,773 | 64 / 38,953 |
| Project tokens per closure | 7,097,751 | 37,202,312 |
| Project tokens per verified closure | 26,261,679 | 47,831,544 |
| Timed errors / tool steps | 294 / 38,769 (0.76%) | 74 / 5,693 (1.30%) |
| Readmissions / session results | 54 / 121 (44.6%) | 15 / 36 (41.7%) |
| Distinct stalls | 11 | 1 |

The median fell 42.3% and p95 fell 59.7%. Verified output fell 30%. Project tokens per verified closure rose 82.1%. The readmission ratio is a retry proxy. This comparison spans different workloads, pauses and changing code. It cannot isolate the effect of the repairs. The goal of 500 verified deliveries a day is still 71.4 times the observed rate.

There were 35 launches across 27 distinct tasks. All seven verified closures came from older work. The two excluded closures had a later gate refusal or weak proof. Project use was 334,820,807 tokens including 308,579,024 cache reads. There were 22 rows with missing token counts and 12 unpriced rows. The reported $30.36 is incomplete. A total of 143 review runs used 104,781,196 tokens. No comparison with a frontier model or increase in model intelligence has been established.

On 9ba8880724, 181 tips were ahead, 110 cached clean. Only T-14581 had a current acceptance in that set. One verification was running and 1,327 remained pending on 1,306 trees for 1,228 tasks. The 936 visible inbox entries overlap with work tracked elsewhere. The contract scan found 1,223 duplicate criterion copies across 49 tasks. Of 937 test runs, 307 unsuccessful runs accounted for 136,349 of 166,513 CPU seconds (81.89%). An unsuccessful run includes useful diagnosis. At 03:54 UTC the host showed 13 GiB available out of 60 GiB, no swap and 886 of 16,303 MiB GPU memory used with 6% GPU utilization.

```sh
python3 scripts/sampo_flow.py --start 2026-12-16T03:53:00Z --end 2026-12-17T03:53:00Z --steps --tests --contracts --inbox --batches --trees
```

The timestamped event window can be replayed while the logs are retained. The inbox, queues and branch snapshots are current at collection.

### Train and recovery results through 03:57 UTC

T-14579 integrated as e0cd60df33 at 03:29:57. The train took 1,088 seconds and reported 15.4 minutes in the gate stage. It did run guard replays. There were zero front test runs. Full postmerge verification remains due. The old receipt counted the letters of `live` as four affected modules. Revert that train with `git revert -m 1 e0cd60df33` on a recovery branch if the code regresses.

| Change | Measured result | Rollback on a recovery branch |
|---|---|---|
| 9ba8880724, live train reporting | Both regressions first failed. 10 checks passed, including zero front checks and ordinary reuse. | Revert 9ba8880724. |
| 6abff026e8, bounded replay batches | The 2,121-case test went from nine processes to four with spare capacity or two under load. All 148 self-gate checks passed. | Revert 6abff026e8. |
| 559edc4ae3, only cache named events | All three malformed names first wrote invalid cache files. 157 combined checks passed after the fix. The T-14583 review logged this exact obstruction. | Revert 559edc4ae3. |
| c874896ba1 and ba78b6c7fb, proof after late task capture | 32 checks for earlier credit, then 49 for class selection and proof, with overlap. A two-change fixture detects one untested reversal. | Revert ba78b6c7fb then c874896ba1. |
| fefc7f1d19, document the browser probe with its signature | 32 browser checks in 89.1 s. Both functional reversals proved on a detached tree using test_fmshot.Capture. The live close before these fixes refused after a 299.17 s scratch timeout. | Revert fefc7f1d19 before the two browser changes listed below. |
| a6d1d15048, read-only reconciliation | 27 checks passed. The report compares start, fork and actual path contents. | Revert the merge with `git revert -m 1 a6d1d15048`. |
| T-12606, recovery from the first escalation | 40 focused tests passed on 4f403bf368. A full pilot precheck still has to finish. | Before integration use ab2cdabaf2 and the preserved answer. After a normal train merge, revert the train's first-parent change. |

The replay comparison used an isolated first pass in each configuration, one worker and 381 inputs. It included 131 labelled cases, 119 short commands and variants of the 131 cases. Two processes took 61.883 s elapsed and 41.815 CPU seconds. One took 24.667 s and 20.882 CPU seconds. Elapsed time fell 60.1% and CPU time fell 50.1%. All 381 verdicts, all flags requiring a rerun and the recorded read set agreed. This measures one replay workload. No equivalent gain in whole trains has been established.

The separate reconciliation run on 9ba8880724 read 802 open lane records. Among 111 matching cached-clean tips, 98 conflicted, 11 simulated cleanly and two were ancestors of the build. The latter were T-14579 and T-14595. No unmerged branch matched all its changed paths. Of 207 older entries, 204 conflicted. T-5083 and T-12076 have related code in the build but different changes in their branches. The run observed input changes for T-14580 and T-14587. Re-read all live inputs before acting. The tool never accepts or closes work.

The new T-10056 lane precheck passed on 507f4a49a1 after 48 checks. T-14578 passed 32 checks and its precheck at a84795a581. T-14596 passed its precheck at f69692de78, then its reviewer made another change. Its earlier result no longer applies. On a separate candidate e497082657, 102 checks passed across T-14581, T-14578 and T-14583. This preserves the discovery source while assigning the concern trigger. Acceptance and live landing must still be checked for each tip. Roll back each candidate in isolation using its pre-integration revision in DECISIONS.md. No acceptance is carried forward to a changed revision.

## December 17 UTC · Measurements through 03:10

| Sampo outcome over 24 hours | December 14, 23:30 UTC | December 17, 03:10 UTC |
|---|---:|---:|
| Distinct verified closures | 10 | 7 |
| Total distinct closures | 37 | 8 |
| Timed tool step p50 / p95 in ms | 111 / 96,773 | 63 / 38,579 |
| Project tokens per closure | 7,097,751 | 39,475,071 |
| Project tokens per verified closure | 26,261,679 | 45,114,366 |
| Timed errors / tool steps | 294 / 38,769 (0.76%) | 71 / 5,579 (1.27%) |
| Readmissions / session results | 54 / 121 (44.6%) | 15 / 34 (44.1%) |
| Distinct stalls | 11 | 1 |

The median step took 43.2% less time and p95 took 60.1% less. Verified output fell 30% and tokens per verified task rose 71.8%. The retry proxy improved by 0.5 percentage points. The comparison spans pauses, different tasks and deployments. There was no 24-hour run on the final build. Step times cover timed tools only.

The 33 launches covered 25 distinct tasks. None of those tasks had a verified closure in the same window. All seven came from earlier work. One other closure had a gate refusal. Total usage was 315,800,565 tokens including 291,734,325 cache reads. There were 20 missing usage counts and 12 missing prices. This measures project cost per delivery including unfinished work. It cannot isolate a model's cost per successful solution.

At collection the index on 605bbd0ee9 showed 181 branches ahead. Of 109 clean entries, 70 lacked a return, 15 had an old return, 20 had a current return, two had a current review, one had a current acceptance and one lacked a brief. The 1,326 pending verification records covered 1,227 tasks and 1,305 trees, plus one running verification. The queue had 2,562 open units and 935 visible inbox entries with overlap.

```sh
python3 scripts/sampo_flow.py --start 2026-12-16T03:10:00Z --end 2026-12-17T03:10:00Z --steps --tests --contracts --inbox --batches --trees
```

Retained test measurements include 889 runs. Of 157,214 CPU seconds, 131,198 (83.45%) belonged to 296 unsuccessful runs. Those runs include useful individual tests, interruptions and timeouts. Three whole suites used 41,810 CPU seconds. Two started at tree 8419a6e43f and one started on 11c912a751 and ended on 93bebcea06. A shared initial tree alone cannot justify using either result as proof. At 03:11 UTC the 16-thread host showed 15 GiB available out of 60 GiB, no swap, CPU pressure of 45.46% over a minute, 855 MiB of 16,303 MiB GPU memory occupied and 2% GPU use.

### Fixes and rollback

Use a new repair branch, revert the named non-merge commits in reverse dependency order, repeat the affected checks and fast-forward the local integration branch only after they pass. For an unmerged task, revert on its own branch and repeat its review. Sampo can add evidence trailers to the last commit. Use the actual lane tip when the table names its precheck original. Preserve the ledger, personal data and pending work.

| Local change | Evidence and remaining limit | Commit to revert |
|---|---|---|
| Skip an unchanged planning refusal after three attempts | Both new tests failed before the fix. 175 checks passed. This removes scheduling passes over escalations. | fe2f8cddb6 |
| Preserve CPU slot ownership for nested documentation and demo checks, isolate scaffold Git identity | Both 18 s probes timed out before the change. They finished in 4.7 and 8.8 s afterwards. The 30-test land run took 32.1 s. | 2c8f1b87ce, d5ec5cb591, 6264beda8e |
| Preserve review search fallback and stop after the third identical incomplete search | 66 checks passed. Changed inputs can proceed. For a repaired tool on the same input, use the normal lane pilot retry. | f449326899 |
| Refresh evidence on the same worker resume | 9 targeted and 93 combined checks. The actual dispatch still verifies the contract and owner. | f5bd3ae4ee |
| Use one Chromium finder and recover the installed DOM test package | Four failing classes became 16 passing tests in 68.4 s on the host, 46.9 s with the interpreter fence and 63.2 s via task evidence. The fence replay used no cached tests. | 605bbd0ee9, 215bb47465 |
| Reserve a lane before running return checks or amending trailers | 3 red regressions first. 120 checks passed including active worker, lead, overlapping pilot and dry-run paths. | 1c3af5a4a4 |
| Sign and share the base replay before independent branch checks | Two simultaneous cold callers made one base replay instead of two. Both branch calls ran. 180 checks passed, including tampered, changed and unavailable cache cases. Live savings remain unmeasured. | e09884850f |
| Keep the private write inventory in one worker | Three tests previously reparsed all modules independently. The scheduled 11-test class took 74 s split and 28.6 s together in separate one-worker runs under varying host load. All 27 combined checks passed with the inventory repairs from T-14596. | e413316d38 |
| Repair T-7010's failure report and its criterion | Unsupported hook output and escaped syntax-error paths were reproduced separately. 71 friction tests passed. Older repository problems remain separate. | Lane 83d0a18d96 then a74d50b14b |
| Repair T-14295 station history | Six red cases first. 67 acceptance and 84 UI/cache checks passed with overlap. Cold and warm builds took 253 and 30 ms. The original lane precheck passed on tree ab5b2a4a072d. | Lane 007e16ce26 then 6251d476cb and 72e0ebbe30 |
| Resolve T-3924 without the old standalone regression or unrelated CLI edit | The merged candidate passed 28 checks. Under simulated strain two lanes waited once instead of three times. A flaky retry tail went from two waits to zero. Live trains already suppress some waits. | Revert 39161e4e6c in the resolved lane |

Test totals overlap. A passing task precheck, an accepted tip, an integrated change and a verified closure are separate outcomes. No result here supplies a missing independent review.

### Next three milestones

1. Close the remaining reviewed train changes and measure shared verification on the live machine.
2. Validate a pinned full build and record the change in outstanding checks and newly launched deliveries.
3. Compare model cost and quality on matched tasks, then test daily capacity with the same verification rules.

See docs/ROADMAP.md for the release checks. These are local results. No remote or main branch was updated.

## December 17 UTC · Delivery through 02:35

The local integration branch is foreman/build. The latest code at collection was e141d4aeff. Two equal 24-hour windows include different work, operator pauses, older tasks finishing and very little time on the latest build. This comparison reports actual outcomes. It cannot estimate a full day on the repaired code.

|Outcome|Reference ending Dec 14 23:30 UTC|Latest ending Dec 17 02:35 UTC|
|---|---:|---:|
|Distinct closures with ordered verification evidence per day|10|**7**|
|All distinct closures|37|8|
|Timed tool step p50 / p95|111 / 96,773 ms|62 / 36,922 ms|
|Recorded project tokens per closure|7,097,751|36,555,449|
|Recorded project tokens per verified task|26,261,679|41,777,656|
|Explicit timed tool errors|294 / 38,769 (0.76%)|67 / 5,407 (1.24%)|
|Readmissions per session result, a retry proxy|54 / 121 (44.6%)|15 / 30 (50.0%)|
|Distinct stalled tasks|11|1|

Timed tool latency fell 44.1% at the median and 61.8% at p95. These samples exclude uninstrumented work and cannot give end-to-end or model response latency. 29 launches covered 23 tasks. None of those tasks reached verified delivery during the window. All seven verified closures came from earlier starts. The reference rate was higher. The observed rate remains far below 500 per day.

The project log recorded 292,443,592 tokens including 269,296,044 cached reads. 18 entries lacked token counts and 11 lacked prices. Project spend includes planning, retries and unfinished work. Tokens per verified delivery increased 59.1%. No dollar saving or model capability improvement has been established. Of 813 test runs, 283 were unsuccessful and accounted for 118,249 of 141,241 CPU seconds (83.72%). Failures, interruptions and timeouts can have different causes.

**What can enter a train.** The cache listed 179 branches ahead and 107 clean entries. Of these, 69 had no recorded builder return, 15 had an old return, 19 a current return, 2 a current review and one lacked an open brief. Only one had current acceptance (T-14595). Old approvals on 18 other clean entries overlap those stages. At 02:28 UTC Git listed 214 task refs outside the build and 482 total local refs outside it, including backups and drafts. The operational cache is narrower than Git ancestry. A clean branch still needs current ownership, review and tests.

At collection, 1,325 pending verification records spanned 1,226 task IDs, with one additional running check. The 2,561 open scheduling units and 934 visible inbox items overlap. Do not add these counts or use them to report delivered work. Reproduce the ledger window with the following command. Inventory fields reflect the moment the script runs.

```sh
python3 scripts/sampo_flow.py --start 2026-12-16T02:35:00Z --end 2026-12-17T02:35:00Z --steps --tests --contracts --inbox --batches
```

### Where time went

A fresh process selecting test_kalevala_inputs and test_face_proofs originally walked 34,931 cases and imported 1,325 test modules. On the same disposable copy with the new discovery code it walked seven cases and imported three modules. The same seven cases were selected. Wall time for discovery alone fell from 9.470 to 0.127 seconds (98.7%) and CPU from 6.687 to 0.076 seconds. A second comparison of seven selection groups included the repository checks, an imported suite, a single class and several named modules. Class sets, test IDs, matched names and whole-class flags agreed in all seven. Startup and filesystem warmth vary. The real isolated proof of nine T-5321 changes took 234.9 seconds before and 170.7 seconds after (27.3% less wall time, one pair).

At 02:04 UTC the 16-logical-CPU host had 11 GiB available out of 60 GiB, no swap, 6,314 of 16,303 MiB GPU memory in use and 1% GPU compute use. CPU pressure averaged 53.76% over a minute. A point sample found a verification suite, an older sweep waiting behind it, and two closures in progress. The load average was above 40 during this work. Short-lived test children, command launches and shared-slot waits matter. More model workers cannot eliminate those waits. The scheduler remained set to two builder positions. The evidence does not establish intentional obstruction by the lead.

The live tally measures delivery and ordered task evidence. Deferred full checks of the integrated build remain a separate obligation. The earlier synthetic 500-task exercise used a stub worker. It gives no model quality result or production delivery rate.

### Repairs and rollback on the local integration branch

These are local commits on foreman/build. The last code change in this handoff is d75138cc45. All 183 operations tests passed separately. Test counts in this report overlap. Start with the most recent dependent change. Use mainline 1 for any merge revert. Preserve task and verification history. To undo a change, create a repair branch at the current build, revert the listed commits in each row in order, run the indicated checks, and integrate only a clean candidate. Keep any later fixes to the same files. The combined scheduler and verifier slice passed 123 tests. A second slice passed 301 of 302 tests in isolation. The private terms test needed the configured host and passed separately.

|Change|Evidence and boundaries|Rollback commits|
|---|---|---|
|Use the lane's checkout for changelog and map ownership at acceptance|The same T-14399 SHA changed from refusal to a clean preflight. An unrelated added line still fails. Verified in test_lane_preflight and test_scope_own_change.|a30b12fe12|
|Move plan scans out of the shared project lock|A real lock hold lasted 50.024 seconds. The fixture halved two brief reads to one. A booked message needs no additional lookup. Concurrent additions and removals survived. 19 PlanNamedBy checks passed. A change after the scan can wait until the next tick.|6366c74712|
|Preserve pending builder exits across re-exec and retry a busy unfinished resume|The old fixture lost the return when a lock coincided with re-exec. The second defect dropped an in-place resume before its lock retry. The corrected code binds recovery to the assignment, commit and owner and caps busy starts at three. 32 runs passed including three repetitions of a previously intermittent case. No historical branches were stamped.|dd2e37e807 then 0f58583abc|
|Bound repeated interruptions of an identical strict full check|The old fixture launched three immediate attempts. The first fix still allowed a fourth after a delay. Final policy retries once, waits five minutes after two interruptions, then records postmerge_probe_stalled and stops at three. Changed inputs or usable independent proof can release the hold. No failure is attributed to a commit on interruption alone.|d7573fd4e9 then df05f9381d|
|Use the task's changed linked modules for reversal checks after a large suite has been deferred|The normal acceptance and repository checks remain. The complete linked set is still owed. Require the same deferred command, a new green control and a failure on each reversal. An untested fixture edit was refused. The original T-5321 probe found 9 of 10 changes necessary. After removing the redundant edit, 9 of 9 were proven in 234.9 seconds on an isolated tree. T-5284 proved 1 of 1 in 25.83 seconds there.|5bd1eb8d4b for the proof selection. Revert f26f9018d8 before undoing the earlier T-5321 optimization.|
|Restore the control guard entry from T-14596 for T-14654|The initial 106-test run failed only on KnownVars. All 29 guard checks passed after the fix, including control promotion and rollback. The wider 147-test slice passed. The other changes on T-14596 remain separate.|2bc87946ec only with equivalent guard coverage|
|Require exactly the documented two permissions on Factory proposals|An over-scoped test token was accepted before the change and refused after it. The API tests cover independent parent revocation and demotion before approval. All 56 security checks passed on the corrected local review record. The code owner retains protected merge approval.|f7f52e2c21 as one unit with its record. The prior tree has a stale review record and must remain local pending review.|
|Show where a clean branch stopped, plus interrupted probes|35 flow tests passed. The categories partition the clean cache. A reviewed change can still need revisions. No record in the display permits publication.|668398448c|
|Avoid scheduling another full sweep while the current tip is already owed by a live verifier|In live mode only, check the runner claim and the current tip's own outstanding fast-merge record. Keep the ordinary full check on a stale, absent or held record. In a two-lane fixture, duplicate full runs fell from one to zero. One task closed, one failed its criterion and stayed open, and verification stayed pending. Eight sweep tests passed. The older process already waiting for its slot was left intact.|41e2aca805|
|Limit test discovery to exact requested modules|52 runner checks passed. Seven comparisons preserved selected test IDs, classes, whole-class treatment and matched selectors. Full runs keep normal discovery.|f7cf1c3e7a|
|Bring T-14556 onto the build and keep evidence from interrupted trials|Both candidate branches yield the same integration tree. 140 checks including Site, Fences and the repository checks passed on it. Two new reproductions showed a missing last launch and lost evidence after an interrupted write. The corrected run passed 142 tests and two disposable CLI fixtures at width two in 4.96 seconds. Fixture results never count as real deliveries.|9da513981e, then fe786f36c5, then git revert -m 1 5987839a27. The independently landed cap is unaffected.|
|Clarify which tests builders run and who owes a missing proof|Before the repair, the same builder rule failed with both the old and new archive caps. Eight other tests passed on both. An agent test required the same command the older rule forbade. The combined rule permits exactly the conditional call and retains the ban on duplicate bookkeeping. A separate pre-existing missing proof notice and 554-character brief failed two tests. The new notice fits in 547 characters excluding the checkout path in this fixture. 196 combined checks passed.|c2a2c8a343 then 7919a3acad|
|Admit the actual tests and bound inherited parallelism|11 admission checks passed, followed by 55 runner and slot checks. One inherited slot started ten fixture tests at once on the old default and one at a time on the new default. Both completed ten. Explicit worker counts still apply.|0e775769aa then 7baaa5f7d7|
|Report the whole deadline and reap streamed timeout children|A two-second check previously reported 1.99966 seconds and left an unreaped shell. A simulated slot wait reduced five seconds to 150 ms for execution. The revised code still timed out, reported five seconds, reaped the direct child and closed the pipe. A held output pipe remains a failure. The 100-check combined suite passed.|3d1c875bf1 then b045fc3156|
|Check both archive limits for T-14556|The old test missed a 10,001-byte payload under a 10,000-byte cap with 64 KiB of tar padding allowed. Extraction refused it. The new test detects the payload overflow as well as total archive overflow. Three checks passed on the task branch. No cap change.|Revert the e141d4aeff merge with mainline 1, preserving the earlier archive implementation.|
|Report the actual landing blocker|The original T-14556 log said the build lacked commits already present. The integration test now checks the same pending merge SHA and reason in the CLI, brief and event. The task stays verifying and no delivery event is written. 41 checks passed.|d75138cc45|

The T-5284 live close on f7f52e2c21 took 397.0 seconds, including 15.5 seconds for verification and 187.1 seconds for the repository checks. The command recorded a strong close with edge and intent review, and detected the one reversed change. This does not settle deferred full-suite records. An existing ledger discontinuity at line 857749 still needs an independent historical receipt.

T-5321's old live attempt detected four reversals before the 600-second proof budget expired. One check timed out and four never started. The new live run on f7cf1c3e7a detected all nine and closed with strong evidence at 02:13:55 UTC. It took 766.5 seconds overall, including 36.5 seconds of verification and 344.5 seconds of affected checks. Sampo still warns about deferred integration tests, a missing link for measure.py and documentation. A separate static check of docs/BASELINE.md proved one path, failed none and left eight historical CLI references unproven. No commands were executed by that check.

The T-14556 merge was held up by a check for the archive test in the latest lane commit. It passed on the original fix and failed after a synchronization merge, even though both files were identical. The added evidence confirmed ancestry and the exact files. The gate still refused completion. A newly reproduced payload limit gap led to the regression check in 696ff2ec3d. The trunk and lane advanced under the publication locks after 173 combined checks passed. No acceptance command was edited. Sampo recorded strong evidence after T-14556 passed all five criteria and the repository checks on e141d4aeff at 02:33:34 UTC. The task remains verifying. The full suite owes 341 linked test files. Git confirms 696ff2ec3d is merged. Wait for the green e141d4aeff23 record and complete suite coverage before closing. No second merge is needed.

The one-slot replay used ten independent unittest cases that wrote monotonic start and end times around a 150 ms wait, with an inherited slot marker and ten available by default. On c2a2c8a343 all ten overlapped. On 3d1c875bf1 only one ran at a time. Runner wall time went from 0.5 to 2.4 seconds, CPU from 2.2 to 0.8 seconds. This intentionally slows nested parallel work. The ordinary check dispatcher can still run multiple jobs through the shared CPU pool. Compound shell wrappers and explicit job counts need separate review. Existing processes keep their launch behavior.

### Next three milestones

1. Drain verified work through the train. Measure the time from builder return to review and acceptance. Require a falling pending count with passing current-tree checks and no lost worker ownership.
2. Replace repeated polling and broad rediscovery with durable handoffs. Replay interrupted work and demonstrate one review and one accepted result per current task revision.
3. Run a matched quality and cost trial. Compare local and stronger routes on the same task contracts, including planning, hard bug fixes, review and all retries. Then measure an uninterrupted day. The target remains 500 verified tasks in 24 hours. No current result shows model parity or sustained capacity.

## December 17 UTC · Closure and generation measurements

During the 24 hours ending 01:19 UTC, five of six distinct closures were verified. The comparable reference day ending December 14 at 23:30 UTC had ten verified tasks. The timed tool p50 and p95 were 58 ms and 35,659 ms, from 111 ms and 96,773 ms. The later ledger recorded 261,868,086 tokens, averaging 43,644,681 per closure or 52,373,617 per verified task. The reference averages were 7,097,751 and 26,261,679. Tool errors were 61 of 5,120 (1.19%) from 0.76%. Readmissions were 13 of 27 (48.1%) from 44.6%. One distinct task stalled, down from eleven. These short, overlapping observations include maintenance. All five verified tasks started before the window or had no matching launch. None of 21 newly launched IDs had a verified delivery.

Fifteen ledger entries lacked token counts and ten lacked prices. The token averages include cached reads and do not estimate a billed cost.

At this snapshot local build 8a913f3461 had 178 ahead task branches, 106 clean, none both clean and accepted at its current tip. There were 930 visible captures, 2,557 scheduling units and 1,319 pending verification records. These counts overlap. The test log showed 260 unsuccessful runs of 723, consuming 86.1% of recorded CPU time. Full command for the historical counters follows.

```sh
python3 scripts/sampo_flow.py --start 2026-12-16T01:19:00Z --end 2026-12-17T01:19:00Z --steps --tests --contracts --inbox --batches
```

**T-5321 generation input experiment.** Compare d460465b03 and df666676c3. The benchmark isolated the ten measures using the growing ledger tail. An otherwise empty temporary project contained 40,000 synthetic no-op events (13,560,000 bytes). The held-out and direction readers returned empty data. Use one warmup and three timed snapshots pinned to the same two logical CPUs with low scheduling priority. The same output digest was observed on both versions. This is a measurement of one component, with no claim about model capability.

|Per snapshot|Before|After|
|---|---:|---:|
|Full counts of ledger lines|10|1|
|Tail queries|10|4|
|Median warm process CPU|326 ms|96 ms|
|Median warm elapsed time|360 ms|147 ms|

The 70.6% drop in CPU and 59.2% drop in elapsed time apply to the synthetic sample. An active ledger of about 337 MiB previously required about 3.3 GiB of logical reads just for the ten counts. Filesystem caching can avoid physical disk reads. The fresh-data regression uses a real test ledger and compares all six selected summaries to separate reads after an append. The sample digest begins f365e1d41b028820. Earlier version 47f8eaa995 measured 93 ms CPU and 110 ms elapsed, but missed an older event when another process appended between readers. The deployed follow-up invalidates the cached counts and queries on a changed file version. If the file changes during the read, the caller falls back to one ordinary query. This is local reuse, with no guarantee of an atomic cross-file snapshot.

### Fixes after the first two closures

* The normal T-5284 closure checked the work, ticked a step and then refused it for lack of a task diff. Its preflight had only examined steps already ticked. The new check examines the steps about to be marked as well. A missing diff now stops both dry and real closure before the first run. An isolated reproduction failed twice on the original code and passed with the fix. Reopened steps with prior evidence still require the diff. Blank run commands are refused. Revert 8a913f3461 followed by d460465b03 on a repair branch to undo both adjustments.
* The same task had no starting commit recorded. The parent ff12cbd327 and tree 194ac49204 were recovered from a5a763f34e after matching the files, task, chronology and unchanged test blob. This enabled the original named commit to count, including the scope and affected-test obligations it creates. It changes no evidence or check results.
* T-5321 reuses generation measurements only within the same project, file version, cutoff, window and event types. The initial combined run passed 114 tests. A separate review exposed the append race. The new reproducer first lost a tick on an append. After the correction all 51 selected tests passed. Revert df666676c3 and 47f8eaa995 together to remove this optimization.
* The T-8640 lesson renderer silently omitted recurring task IDs beyond four. It was introduced by the earlier integration. The repository check caught it on two runs. Commit 3fef16e9cf uses the established formatter to show the omitted count. The seven related checks and a later combined 20-test run passed. Revert 3fef16e9cf only with a replacement that meets the same check.
* The T-5284 fallback for an oversized set ran the repository checks for 387.4 seconds, including 194.5 seconds waiting for admission. A second 111.9 seconds reproduced the same lesson failure. The usual 120-second limit for whole retries did not apply on this path. Commit d386690b4f uses the configured limit and preserves failures. The regression previously accepted a second simulated pass on an over-budget attempt. Four focused tests and the 45-test follow-up passed. The avoided replay is an estimate from those run records. Revert d386690b4f to restore the previous policy.

## Verification after local integration · December 17 UTC

The 24 hours ending at 00:48 UTC include roughly 20 minutes after the first publication and six minutes after the second. These are overlapping rolling windows. Pauses, different task mixes and late closes affect the results. They cannot measure sustained improvement.

|Measured outcome|24 h ending Dec 14 23:30 UTC|24 h ending Dec 17 00:48 UTC|
|---|---:|---:|
|Distinct verified completions|10|3|
|Timed tool step p50 / p95|111 / 96,773 ms|57 / 33,890 ms|
|Project tokens per distinct closure|7,097,751|61,317,874|
|Project tokens per verified ID|26,261,679|81,757,165|
|Explicit tool error rate|294 / 38,769 (0.76%)|58 / 4,896 (1.18%)|
|Readmissions per session outcome|54 / 121 (44.6%)|13 / 25 (52%)|
|Distinct stalled IDs|11|1|

There were four distinct closures, 24 launches and 19 launched IDs in the later window. All three verified completions came from older work. No newly launched task reached verified delivery in that window. Of 681 test runs, 245 were unsuccessful, consuming 111,474 of 129,223 recorded CPU seconds (86.3%). The token ledger reported 245,271,496 tokens including 225,846,187 cached reads. Fourteen rows lacked token counts and ten lacked prices. The step sample covers timed tools only. No reliable dollar saving or model quality change can be inferred.

At collection time the merge cache on a5008189a4 showed 176 ahead branches, 104 clean and zero clean tips with a current acceptance. The 928 visible captures and 2,553 scheduling units overlap. There were 1,313 pending postmerge records spanning 1,219 task IDs, 870 of them requeued records. One additional verification was running. T-5684 had settled. Recompute the historical counters with the following command. Live inventory will change.

```sh
python3 scripts/sampo_flow.py --start 2026-12-16T00:48:00Z --end 2026-12-17T00:48:00Z --steps --tests --contracts --inbox --batches
```

### What changed after the second integration

The prior seven reviewed task IDs were present on local foreman/build at a5008189a4. The T-5684 conflict settled and one verifier advanced from the current-build shape checks into the full suite. A full result was outstanding. The original installation is preserved, with no remote publication.

* T-14651 fixed the test setup in plugin/tests/test_usage_age.py. The helper supplied custom spawn limits that always tell the native hook to defer. Four stale-reading cases failed with the compiled hook before the fix. All 13 tests passed under the normal runner in a private process namespace. The first isolated run used Landlock and its runner could not inspect its own task directory. Its failure is excluded from pass claims. The second regression check exercised each of the four settings separately in 91.0 seconds for the module.
* T-14650 removed an unsupported assumption in plugin/tests/test_fast_equiv.py. A synthetic all-deferred sample reproduced a failure with identical Python and Rust results. The same sample plus a fixed read and untyped agent passed both tests in 40.1 seconds. The follow-up handles a complete first line and disappearing transcript files. Both compiled classes passed together, four tests in 106.4 seconds. All locally supplied samples were synthetic. Nothing changed in production admission.
* A four-task replay on 9b6999c1cc passed 22 tests in 77.9 seconds. An extra verbose run confirmed all three card predicate methods executed. The normal close ran the saved checks on T-5120 and T-5670 after independent review. These are older implementations. T-5120 spent 24.8 of 76.4 seconds verifying, 18.8 checking affected files and 19.6 in the final completion step. Its five methods ran in 12.2 seconds. Each of the three evidence rows references that same run. Count one task. T-5670 spent 12.7 seconds verifying and 45.6 seconds in the final completion step out of 78.6 seconds. Its three card methods also passed separately in 5.4 seconds. Sampo could not reconstruct the original Git starting point and still warns of the historic ledger cut documented in GAPS.md.
* T-5284 now links 15 documentation groups to more relevant checks. There are 143 references to 96 distinct statically resolved tests for 82 keys. Nine focused tests passed and an empty map reported every missing key. T-5321 tests unread values among passing and failing direction measures, excludes raw details from generated packs and checks recovery in the next generation. The two input tests passed in isolation and through the runner.

The integrated test and documentation tree at e6a36ff404 passed 37 tests in seven classes through Sampo's runner in 207.4 seconds, using 103.3 CPU seconds. This run includes the six relevant modules. Two old T-14205 preview processes were stopped after checking their identities. The active one consumed about half a core in a two-second sample. No sustained host-wide saving has been measured.

**Rollback.** Use a fresh repair branch. Revert 531a27fd57 before reverting merge 9b6999c1cc with mainline 1. Revert 605d8aa1c8 before reverting merge 0a2bc4449e with mainline 1. The additional test coverage and documentation links can be removed separately by reverting dd311dcc82 and eae061aba2. Reopen affected tasks through the CLI if their proof no longer holds. Preserve existing logs, postmerge records and historical evidence.

## December 17 UTC · Resumed operation and recovery candidate

Sampo's local foreman/build advanced from ed55808513 to cb51a4dd35 at 00:28 UTC. The earlier suspension is historical. A single lead and scheduler were active. The recovery merge 4fe0ea557b includes the fixes through 754ba52c64. Three reviewed task tips then landed individually. All three entered the verifier as pending with six supplemental checks each. No completion is credited here. The separate routing fix was picked as cbbb547601 on T-14595. Its review and final adoption are separate.

|Observed measure|24 h ending Dec 14 23:30 UTC|24 h ending Dec 16 23:55 UTC|
|---|---:|---:|
|Distinct verified completions|10|2|
|Timed tool p50 / p95 in ms|111 / 96,773|57 / 32,672|
|Project tokens per done ID|7,097,751|72,767,270|
|Project tokens per verified ID|26,261,679|109,150,904|
|Explicit timed tool errors|294 / 38,769 (0.76%)|49 / 4,545 (1.08%)|
|Readmissions per session outcome|54 / 121 (44.6%)|11 / 20 (55%)|
|Distinct stalled IDs|11|1|

The later day includes the operational pause. The lead was active for roughly seven hours. Both verified IDs came from older work. Of 19 launches covering 16 IDs, zero had an ordered verified completion within the window. Of three distinct close IDs, one had a subsequent refusal. Tool medians were 49% lower and p95 was 66% lower. The time windows differ in load, duration active and task mix. The new candidate was outside both measurement windows. These observations cannot establish that the candidate caused a speedup. Reported token cost increased sharply. Eight spend rows were unpriced and ten lacked token counts.

**Where the time went.** Of 614 recorded test runs, 217 were unsuccessful. Those runs accounted for 102,983 of 117,424 recorded CPU seconds. They include diagnosis and interrupted runs. Five changes landed but were still verifying at 23:55. The verifier was working on a November 22 merge with seven revert invalidations. The merge of T-14592 spent 5,160.7 seconds in gates. Sampo hit its outstanding-work cap 145 times after resumption through 23:55. Each of 26 escalations had the missing-reader fingerprint. Of the first 25, the next matching review returned 16 approvals and nine requests for changes. Keep independent review.

**What changed.** A short pooled check used to admit only 2 of 8 jobs in the reproducer. All eight now run. A 30-test cold check finished in 68.3 seconds with the original 560-second budget. The archive-only test count now agrees with Git at 34,918 definitions. A simultaneous eight-thread routing test did one library scan instead of eight. Three normal-priority background commands used about three cores during a burst. The adaptive launch probe limited them to one shared logical CPU at nice 19 and preserved the parent affinity. No live daily capacity is inferred from these checks.

**Verification.** The first fenced diagnostic ran 563 tests with six failing classes. Follow-up checks reproduced and addressed all six. A combined selection passed 357 checks in 269.6 seconds. The complete 563 were not rerun as one group. The status report passed 33 tests. The T-14595 routing branch passed three RoutedHome checks. A separate shape run caught a missing ownership check. After correction the expanded set passed 121 tests. Cancellation handling passed 26. Verifier setup passed 20. These sets overlap.

**Deployment evidence.** The latest failing verification and its retry spent 807.26 recorded CPU seconds on runs with repeated Rust tool failures. The private-home probe reproduced the missing compiler setting. Cargo 1.99.1 was found after pinning tool locations. Three native checks passed in the first sandbox. Its user namespace hid system linker ownership. Under Landlock with the original ownership checks, all four passed twice in 111.2 and 173.9 seconds. This proves those cases, not an entire build. All 66 combined tests for the latest train, three reviewed tips and both previously failing documentation classes passed in 48.4 seconds. The plugin, site and scripts trees were identical to those published. Full repository verification, measured cost improvement and an uninterrupted live day are outstanding.

### First publication snapshot

The rolling day ending December 17 at 00:30 UTC includes about 94 seconds on the new build. It is too early to measure a live gain. Use the original baseline above for context. No agent or trace text is needed to reproduce the report.

|Measure|Latest 24 h|
|---|---:|
|Verified / distinct closures|2 / 3|
|New launches / unique tasks / verified from those launches|22 / 17 / 0|
|Timed tool step p50 / p95|58 ms / 33,310 ms|
|All recorded tokens per closure / verified task|76,231,879 / 114,347,819|
|Explicit tool errors|53 / 4,756 (1.11%)|
|Readmissions per session outcome|13 / 23 (56.5%)|
|Stalled tasks|1|
|Unsuccessful test runs|234 / 648 (36.1%)|
|CPU on unsuccessful runs|108,582 / 123,390 seconds (88.0%)|

The spend ledger counted 228,695,638 tokens including 210,251,073 cache reads. Twelve rows lacked tokens and nine lacked prices. Cost per delivery is incomplete. The 00:30 inventory showed 180 ahead lanes, 108 clean and four with current acceptances. It also found 925 visible captures and 2,550 open scheduling units. These measures overlap. The batch graph has one cycle containing 35 nodes. Separating 22 hosts in a read-only preview removes the cycle while keeping 22 verification steps. Seven require review first. No brief, owner or dependency was removed by this preview.

```sh
python3 scripts/sampo_flow.py --start 2026-12-16T00:30:00Z --end 2026-12-17T00:30:00Z --steps --tests --contracts --inbox --batches
```

Time-bounded outcomes can be recomputed while the source records remain. Inventory fields ending in `_now` reflect the checkout at invocation time.

### Second local integration

Of the four clean accepted tips at 00:30 UTC, one already had its code and test on the build. The repeated capture test was retained and the missing release note reconciled. The remaining changes cover lesson measurement, card undo and guard checks. Five checks passed on the subsequent T-12388 test update. Do not count a branch reconciliation as a new delivery. The verifier adopted the first build and all three installed tool locations. T-5684 still needed a fresh conflict verdict when this follow-up began.

The combined plugin and command changes passed another 125 checks in 168.4 seconds. The T-12388 test update followed separately. The isolated runs include 129 checks on the first published build with the documentation overlay, 65 on lessons and captures, 70 on the card integration and 229 on the guard integration. The guard tests used unittest and include 47 writer checks. A single loaded-machine probe showed about 0.31 extra seconds to scan the 316 KB runner. Eight simultaneous pairs of card writes produced one success and one stale refusal per pair, with exact undo. The shared lock covers cooperating Sampo processes with one state directory. It cannot serialize arbitrary external editors or guarantee recovery from power loss.

### Rollback and the next releases

Revert only installed changes on a new branch after checking current ownership and rerunning their tests. For merge commits use `git revert -m 1` on the integration named below. For a cherry-pick use its actual local hash. No queue or Git history restoration is needed.

|Change|How to undo|
|---|---|
|Verified system directories in the write fence|Revert 7827fb8963. Retain fail-closed checks for untrusted paths.|
|Short run admission and truthful cutoff reasons|Revert merge ee6d2ca064.|
|Lead claims|Release outstanding claims using their returned tokens, then revert merge d69f2a91d1.|
|Terminal events and scripted judge routing|Revert merge 30a3d1417a.|
|Site counts in archived checks|Revert merge e8637a24ab.|
|Strict verification of rebuilt records|Revert merge 243d610527. Preserve pending records.|
|Reader retry and reporting|Revert a199dfebdb and 941fb6257c for the retry and status report respectively.|
|Detached CPU limits|Revert cd4eb5c2f8. Existing children retain their affinity until exit. See DECISIONS.md for temporary masks.|
|Reaper and temporary-home protections|Revert 5fd461e7b1 or 8dcaf9978d only with replacement isolation tests.|
|Test fixtures|Revert b3e4c736b0, 9d513d1611 or d9585c1aaf individually.|
|Concurrent library scans on the routing branch|Revert cbbb547601 on T-14595.|
|Rebuilt shape ownership, interrupted runs, verifier tool homes|Revert 68e8269a3e, 750e79f300 or 754ba52c64 respectively.|
|Three local task merges|Revert with mainline 1 in reverse order as needed. T-14554 is cb51a4dd35, T-14620 is 61a8fecd80 and T-12388 is 470a91e706. Invalidate any affected verification receipts.|
|Latest updates|Use mainline 1 for the T-12388 regression 0d1137e808, T-11659 guard merge d3304a9407 or T-6819 card merge c8c1ab3f08. Preserve the backup permission and serialization fixes if keeping card undo.|
|Lesson scoring and capture history|Revert 9ccec9dc61 before the T-8640 merge 783bd746f0 with mainline 1. T-6961 merge c50de0f952 changes only the release note. No task data rollback is necessary.|
|Complete recovery integration only|After considering dependent changes, revert 4fe0ea557b with mainline 1. This preserves T-14601. Do not also revert individual fixes in the same operation.|

Next ship the verified backlog drain, event-driven handoff and cost-controlled 24-hour run described in [the current roadmap](docs/ROADMAP.md). [The baseline](docs/BASELINE.md) gives the measurement boundaries.

## Historical checkpoints before resumption

**Claude and the Sampo runner remain suspended.** Changes are integrated in the local checkout. The running image has not demonstrated them. The throughput target of 500 verified tasks per day is still open. No evidence in the sampled lead responses supports intentional interference. Repeated queue accounting, CPU contention, delayed adoption and misleading close counts all have direct evidence.

## December 16 UTC · Claude handoff through f5a3a30873

**[Start with the handoff](HANDOFF.md).** This local checkpoint adds 58 retained changes across 72 files since 567058e2b7, excluding the inbox prototype and its revert. The three agents' reviewed tips are integrated. Claude and the live runner are still stopped. No managed project, live task status, main branch or remote was changed in this batch.

**The scheduler completed 500 scripted repairs in 689.401 seconds** at e606cfb832. Twenty batches of 25 each peaked at three workers, with zero scheduler retries, stalls or unmatched launches. Each failed check had to pass after repair and the committed file had to match. A previous run stopped after 150 verified tasks when only 24 of 25 sessions appeared. That cause is unresolved. The first 100 of the successful trial took 136.924 seconds, 14.1% longer than the previous 120.024 under different load. See [the measurements and limitations](docs/BASELINE.md).

**Spend less on repeated work.** For 32 held-out synthetic inbox decisions, local 4B and 9B models used 4,076 tokens instead of 9,991 and 3.831 seconds instead of 12.080. Correct decisions rose from 24 to 28. Four paraphrases were missed. The [local evaluation](docs/LOCAL_EVAL.md) covers triage only. An initial grouping regression was reverted. A separate replay of 40 overdue requests reduced calls from 40 to 10. Model suggestions cannot close a task.

**Queue and branch results.** Shared selection removed 1,318 repeats from 6,086 matches across 28 Sampo briefs. The 4,768-test diagnostic found 19 failing classes. A pilot formatting error, stale assumptions about ledger events and empty land results, strict-reader coverage, oversize skills and a missing command-map entry were corrected. All 229 checks in the failed classes and new selections passed together at 5a8a848dad. This is a selective replay across revisions. The current-review screen refused six more stale audits among 85 merged candidates. Mixed merges can no longer use explicitly foreign files for a task's step proof. Pilot failures stay on the original task by default. [Nine reconciliations](docs/LANE_REVIEW.md) accounted for eleven old branch names. Of 474 still outstanding, 461 had conflicts in the last census. All 1,499 current requests remain subject to their own proof and closure gates.

|Production measure|Before|After this batch|
|---|---|---|
|Verified tasks per day|10|No new production day|
|Step p50 / p95|111 / 96,773 ms|No live sample|
|Tokens per completion / verified task|7,097,751 / 26,261,679|No live completions|
|Tool errors / readmissions|0.76% / 44.6%|No new rate|
|Stalled tasks|11|No new live observation|

**Final checks.** The 167 combined checks on f5a3a30873 and 174 script checks passed. A separate map check caught a regression in the visual command documentation. At fd7e7ece55 three entries moved without changing their text, restoring 4,552 bytes of space. All 94 documentation, doctor and hygiene checks passed. Reverting fd7e7ece55 alone restores the failing reserve. Revert ed5ab53af0 afterward only if also dropping the command documentation.

**Rollback and next deliveries.** Use the commit table below, newest dependent changes first, on a separate branch. For the complete prior state branch from 567058e2b7. Keep 4129a07229 paired with ad6617e479. History-only merges changed no files. The next three milestones are verified closure of current landings, a paired quality-per-token comparison and a controlled full-day throughput trial. [Roadmap](docs/ROADMAP.md) and [remaining gates](GAPS.md) give criteria and restart limits.

## December 16 UTC · Queue checks and builder prompts through 72f1a4f599

**Twelve fixes across 34 files, including five commits from the three agents.** On the same 1,499 records, 243 briefs now resolve every named test, up from 239. Unresolved positions fell from 25 to 16. The 210-test integrated run covered 15 of the 52 methods tied to the four newly covered briefs. All 37 remaining methods passed in one additional run. These historical requests have [scope differences](GAPS.md) that still need review. No live tasks were closed.

**Less work per attempt.** Across 49 open records containing repeats, builder task text fell from 581,590 to 324,057 characters in replay (44.3% less). Eight would fit under the existing limit. Every original check retains its own number. A cold planning lookup for eight missing selectors fell from 187.55 to 0.14 ms while returning identical errors. These measurements cover specific operations. [The baseline](docs/BASELINE.md#december-16-utc--builder-prompt-and-intake-checks-through-72f1a4f599) separates them from delivery rates and model costs.

**Proof and recovery.** New automatic intake batches require current evidence for each member. Three invalidated reviews returned to the reader in a four-record fixture. Incomplete reviewer searches no longer count as clean, and the model retry checks time after waiting for its reservation. Temporary away messages no longer generate standing rules in the tested cases. The scope of mandatory review and the machine’s CPU limits are unchanged.

The unattended width-three trial at 72f1a4f599 completed all 100 scripted tasks in 120.024 seconds, 8.5% less wall time than the 131.205 seconds at d0d79cfb4c. Every task failed its first fixture check, then passed after repair and independent Git readback. Zero stalls, retries, unverified completions or unmatched launches. Different host load can affect single runs. This trial has no model token cost or live delivery sample.

|Production measure|Before|After this batch|
|---|---|---|
|Verified tasks per day|10|No new production day|
|Step p50 / p95|111 / 96,773 ms|No live sample|
|Tokens per completion / verified task|7,097,751 / 26,261,679|No live completions|
|Tool errors / readmissions|0.76% / 44.6%|No new rate|
|Stalled tasks|11|No new production observation|

**Remaining work and rollback.** [Three historical branch reconciliations](docs/LANE_REVIEW.md) preserved the existing code. Of 485 outstanding branch names, 472 conflict. None of 204 linked tasks justified automatic closure. For rollback, branch from bb0883c3cc for comparison or revert the individual commits listed below in reverse order. Release or settle any new intake groups before reverting that gate. Keep prior logs and existing task files intact.

The [next milestones](docs/ROADMAP.md) are to resolve outstanding acceptance and ownership gaps, compare local builders and leads on matched hidden tests with cost receipts, then measure sustained Sampo-only delivery after maintenance. Claude and the live runner remain paused.

## December 16 UTC · Ordered tasks and batch ownership through f888f740cf

**All 691 integrated tests passed in 188.1 seconds, plus 171 recovery-script checks.** The three agents contributed 22 of the 28 new changes in this batch. Since the recovery starting point, 595 agent commits across 730 paths are integrated. The [branch log](docs/LANE_REVIEW.md) accounts for seven more historical names, leaving 488 names for 480 distinct tips. No held checkout was switched. Neither service was restarted.

**One pass over the pending work.** On identical inputs, median bulk recall fell from 3.1758 to 0.4553 seconds, an 85.7% reduction. All 840 results and eight comparison samples matched. The full grouping pass took 1.193 seconds. It found 522 possible prior implementations. The new check prevents dropping a task on a line reference alone, requires a current review and rejects a changed contract or citation. No proposed move was applied to real tasks.

**Queue accuracy.** Of 3,108 captured and planned records, 925 members already belonged to open batches. Reusing the queue's ownership rule reduced the reported standalone count from 2,789 to 1,864. These are corrected counts, not completions. Of the separate 1,499 queue and inbox records, 239 have fully resolved named checks. There are 25 unresolved positions, down from 28, plus 420 unsupported positions and 1,107 briefs without explicit criteria. See [the measurements and scope](docs/BASELINE.md#december-16-utc--batch-ownership-and-recall-through-f888f740cf).

|Production measure|Baseline|After this checkpoint|
|---|---|---|
|Independently verified tasks/day|10|No new production day|
|Step p50 / p95|111 / 96,773 ms|No live sample|
|Tokens per completion / verified task|7,097,751 / 26,261,679|No live completions|
|Tool errors / readmissions|0.76% / 44.6%|No new rate|
|Stalled tasks|11|Both systems held|

**Capability and cost.** An isolated Smith sequence took two dependent tasks through edits, commits and session-bound proof with scripted responses. The card retry fixture used two writer calls instead of five and reached both requests. Clipped requests now retain their distinct keys. The example writer counts unsuccessful paid attempts. Hooks cap candidate probes, skip repeated reads and reject invalid timing samples. Large-task close checks branch identity and refuses a changed release note. An interrupted wait can still lose unwritten credit if the record lock stays busy through process death. No new live quality, cost or throughput result is available.

**Rollback.** Compare the pre-batch tree on a branch from 02e87bba6f. Use the commit table below in reverse dependency order, then repeat the relevant checks. Historical reconciliation merges changed no files. Keep existing tasks, audit records and interrupted work. See [decisions and rollback constraints](DECISIONS.md) for the review key and unchanged CPU limits.

The [next three milestones](docs/ROADMAP.md) are reviewing independent requests against the original criteria, running matched builder and lead trials, and measuring a Sampo-only production day after maintenance. See the [remaining gaps](GAPS.md).

## December 16 UTC · Grouped recovery through c111eca871

**33 briefs across three batches passed their selected checks.** Within each batch, grouping reduced 3,509 requested method invocations to 1,756. This saved 1,753 invocations on the successful comparisons (50.0%). A first run of the 672-test selection failed on a multiline recovery note. Both the recovery and capped paths failed in reproduction. All 673 tests passed after the fix. A release audit also found the earlier prefetch refactor had left its explanation on the wrong function. All 27 associated checks passed after correction. No live brief was closed.

|Production measure|Baseline|After this checkpoint|
|---|---|---|
|Independently verified tasks/day|10|No new production day|
|Step p50 / p95|111 / 96,773 ms|No new production steps|
|Tokens per completion / verified task|7,097,751 / 26,261,679|No new production completions|
|Tool errors / readmissions|0.76% / 44.6%|No new rate|
|Stalled tasks|11|Claude and the runner remain held|

**What got faster.** In a three-sample same-host fixture comparison, brief generation fell from 264 to 240 ms and three local landings from 4.320 to 4.132 seconds. Three closures after earlier merges took 2.426 seconds, 0.06% slower. A separate 100-task scripted trial completed in 131.205 seconds with no stalls, retries or false closes. These trials measure the CLI and orchestration overhead. They do not predict performance with live models.

**Useful context and cost.** Short grouped descriptions below 32 characters fell from 1,049 to 13, all originally short. The added text uses 86 more characters per group on average within the prior limit. Workers recheck dependencies, assignment and order at dispatch. Model fallback respects the session ceiling. In the routing regression, unfamiliar words can no longer flip the classification by themselves. The live Board's shared feed starts with zero hidden drawing surfaces, down from 15. See [the measurements](docs/BASELINE.md#december-16-utc--grouped-requests-and-pipeline-comparison-through-af9509c1a5).

**Backlog.** In the same 1,499 queue and inbox records, fully resolved named checks rose from 231 to 239, unresolved positions fell from 40 to 28, 420 positions require different checks and 1,107 records have no acceptance rows. An empty or unnamed record needs explicit scope and proof. Verified production throughput and small-model parity remain unmeasured during maintenance.

**Integration and rollback.** Since 9e7a695e20 this batch has 33 new non-merge changes across 52 paths. The 98 documentation, compatibility, proposal and source checks passed after registering the new proposal module. Three agents contributed 16, bringing the integrated agent total to 573 changes across 717 paths. Four [reviewed histories](docs/LANE_REVIEW.md) account for six names and 29 historical commits with no file changes at reconciliation. The 495 other names represent 487 tips. Use a separate branch from 9e7a695e20 to compare the pre-batch tree. For individual rollbacks follow the commit table below in reverse dependency order and rerun the named checks before merging. Keep audit records and membership controls intact. [Decisions](DECISIONS.md) lists dependency and compatibility details.

The [next three milestones](docs/ROADMAP.md) are ordered task and retry recovery, blind model comparisons and a full day of Sampo-only production measurement once the maintenance hold ends. [Open dependencies](GAPS.md) include live qualifications and safe evidence for legacy work.

## December 16 UTC · Faster verification through c865bf0f37

**The five-minute milestone passed.** The 229-test group dropped from 372.8 seconds to 218.4 seconds in the matched comparison, 41.4% less wall time and 43.6% less CPU. The literal five-minute command subsequently passed in 230.5 seconds at f87db1c1ed and 199.6 seconds at c865bf0f37. All 229 tests passed, as did 163 integration checks and 171 recovery script checks on the candidate. Keeping workers warm is limited to verified fixture environments. A new test proves that two explicit closes can share one current trunk check and that a subsequent regression fails.

|Production measure|Baseline|After this checkpoint|
|---|---|---|
|Independently verified tasks/day|10|No new production day|
|Step p50 / p95|111 / 96,773 ms|No new production steps|
|Tokens per completion / verified task|7,097,751 / 26,261,679|No new production completions|
|Tool errors / readmissions|0.76% / 44.6%|No new rate|
|Stalled tasks|11|Runner and Claude suspended|

**Batching.** Two isolated runs covered 96 distinct briefs. The first passed 433 tests in 155.3 seconds, the second 495 in 205.3. Sharing avoided 1,084 of 2,012 invocations (53.9%). This is diagnostic coverage across two revisions. The 106-entry interface brief reduced to 13 distinct checks, all passing. No live task was closed. In the same queue and inbox snapshot, fully named briefs rose from 221 to 231 of 1,499 and unresolved positions fell from 56 to 40. Another 420 positions need other verification paths and 1,107 briefs have no acceptance rows. See the [measurements](docs/BASELINE.md#december-16-utc--bounded-verification-through-c865bf0f37).

**Reliability and cost.** New safeguards preserve interrupted spend records, insist on applicable merge evidence and reject incomplete reviews. Optional builder budgets use verified history. The brief can supply the relevant test class within the existing size cap. Failure analysis on 10,000 synthetic errors fell from 24.95 to 0.18 CPU seconds. An old split timing estimate of 10,153 seconds now yields to a measured 0.37-second complete pass. These comparisons do not measure model intelligence, live cost savings or sustained throughput.

**Integration and rollback.** Starting at cbc85ef902, 60 new non-merge commits include 57 retained changes and three records for the cache experiment and its two branch reverts. The three agents authored 48 of these commits, bringing their cumulative integrated count to 557 over 698 paths. Five [reviewed tips](docs/LANE_REVIEW.md) account for seven historical commits. The 501 other original refs include 218 occupied worktrees. All local work is on branches. For individual rollbacks, revert the listed changes in reverse dependency order on a new branch and rerun their tests. See [decision details](DECISIONS.md) for the two combined resolutions and outstanding accounting records. The whole pre-checkpoint source can be recovered on a separate branch from cbc85ef902 without resetting shared history.

**Next three milestones** are recovery of missing acceptance coverage, matched quality and cost trials for builders and leads, and a Sampo-only 24-hour throughput trial after maintenance. See [the plan](docs/ROADMAP.md) and [remaining gaps](GAPS.md).
## December 16 UTC · Less repeated work through 9b01d18225

**All 2,187 distinct checks passed for 26 Sampo briefs in 712.2 seconds on e3701fc311.** They replaced 6,096 requested invocations, avoiding 3,909 duplicates (64.1%). The first run exposed 11 fixture failures. Updated tests now exercise process ownership, independent Git identity and real browser extraction in an isolated home. No production task was closed by a diagnostic.

|Production measure|Baseline|After this checkpoint|
|---|---:|---|
|Verified tasks per day|10|No new day|
|Step p50 / p95|111 / 96,773 ms|No new steps|
|Tokens per completion / independently verified task|7,097,751 / 26,261,679|No new completions|
|Tool error / readmission|0.76% / 44.6%|No new rate|
|Stalled task IDs|11|Runner held|

**Measured improvement.** On the same read-only data, replay time fell 47.1% and peak memory fell 86.9% (603 → 79 MiB). The complete rule check used 55.5% less CPU and about 12 MiB more peak memory. Stop checks on 705 synthetic lanes went from 1,409 history queries to two. Eight simulated advance checks took 101 ms at width four and 401 ms at width one. An immediate lock failure stopped at three attempts instead of 530 in a simulated minute. See [measurements and limitations](docs/BASELINE.md#december-16-utc--shared-verification-and-report-memory-through-9b01d18225).

**Queue and verification.** Across the same 1,499 queue and inbox briefs, named acceptance selections rose from 1,051 to 1,085 positions. Fully selectable briefs rose from 207 to 221, or 753 to 772 across all 3,641 open briefs. 56 unresolved and 420 unsupported queue and inbox positions remain. 1,107 briefs have no acceptance rows. Combined runs passed 237, 171, 110, 77, 73, 70, 54, 45 and 29 tests. The script suite passed 168. Batches overlap. The separate hook and inventory diagnostic is recorded in [remaining evidence](GAPS.md). There is no new production cost or quality measurement.

**Local delivery and rollback.** 60 implementation and test commits follow 5f52148537, including 48 by the three agents. The agents have contributed 509 integrated changes across 666 paths so far. Seven [reviewed branches](docs/LANE_REVIEW.md) added 20 historical commits through merges with no file changes, leaving 506 original refs outside. Preserve the 218 attached worktrees. For an individual rollback, revert the listed change on a fresh branch and run its checks with the dependent changes in [decision order](DECISIONS.md). To roll back the checkpoint together, restore the tracked tree of 5f52148537 on a repair branch, commit it and rerun checks before integration. Keep historical records, private copies and untracked work intact.

**Next three milestones.** Bring the 229-test group below five minutes at equal coverage, compare matched lead and builder routes on quality and cost, then measure sustained Sampo-only operation after maintenance. Claude and Sampo remain paused. 500 verified completions per day and general frontier-level performance have yet to be demonstrated.

## December 16 UTC · Shared reruns and verified recovery through f8acca1d7d

**59 additional checks resolve across the same queue and inbox.** The number of briefs with full named selections rose from 198 to 207 of 1,499. Across 3,641 open briefs it grew from 733 to 753. Two isolated runs passed all 90 and 532 tests respectively for 32 briefs. Sharing the checks avoided 1,424 of 2,046 requested invocations, or 69.6%. These are test results. No live task was closed by the diagnostic.

|Production measure|Baseline|After this checkpoint|
|---|---:|---|
|Verified completions per day|10|No new day|
|Agent step p50 / p95|111 / 96,773 ms|No new steps|
|Tokens per completed / independently verified task|7,097,751 / 26,261,679|No new completions|
|Tool error / readmission|0.76% / 44.6%|No new rate|
|Distinct stalled IDs|11|Runner held|

**What improved.** A 457-brief replay isolated 47 current tests from 13,504. All 47 passed in 20.8 s. Ranking 100,500 synthetic filenames used 8.12 ms median CPU instead of 25.45 ms and about 0.1 MB peak traced memory instead of 16.1 MB. A repeated failed search stopped after two additional model calls instead of five. Local scores now keep each model separate, and missing comparison results cannot reuse older wins. The terminal Board uses the shared feed. See [measurements](docs/BASELINE.md#december-16-utc--failure-retries-and-current-queue-coverage-through-f8acca1d7d).

**Verification.** The lane and pilot batch passed 817 tests. Other combined batches passed 405, 107, 255 and 268 tests. The script suite passed 164. Batches overlap. The new acceptance scans exposed a hook startup regression and an unsafe timing destination in a temporary account. Both now have passing checks. Saved-output queries protect multiline secrets even when the query starts inside the value. A historical guard suite still expects one broader command allowance. Its original branch remains separate.

**Local delivery.** 66 ordinary changes follow 192eaac2ce, including 53 from the agents. Their cumulative contribution is 461 integrated commits across 633 paths. Undo individual changes with the rollback table below on a new repair branch and rerun the corresponding checks. For a full rollback on a branch restore the tracked tree of 192eaac2ce, commit the restoration and recheck it before merging. Keep user state, untracked work and held sessions intact. See [decision order](DECISIONS.md), [retained branches](docs/LANE_REVIEW.md) and [remaining evidence](GAPS.md).

**Next three milestones.** Verify merged-lane closure and coverage changes, measure paired model quality and cost, then demonstrate sustainable delivery in a controlled Sampo-only run. Claude and Sampo remain paused. Neither 500 per day nor a general small-model capability improvement has been measured.

## December 16 UTC · Shared queue results through eafc4a5a8c

**94 more checks are runnable on 20 queue or inbox briefs.** Full named selections rose from 190 to 198 of 1,499 IDs. Across all 3,641 open Sampo briefs, 138 more checks resolve and 733 briefs have full selections, up from 701. No live task was closed by this work. The maintenance hold remains active.

|Production measure|Before|After|
|---|---:|---|
|Verified completions per day|10|No new day|
|Step p50 / p95|111 / 96,773 ms|No new steps|
|Tokens per completed / independently verified task|7,097,751 / 26,261,679|No new completions|
|Tool error / readmission|0.76% / 44.6%|No new rate|
|Distinct stalled IDs|11|Runner held|

**What ran.** One 63.96-minute isolated run combined 119,560 requests into 13,377 tests for 457 briefs. Eleven failed classes implicated 97 briefs. All eleven passed in a 49-check rerun after repairs. A second run combined 4,874 requests into 1,330 tests for 58 briefs. It found a missing guard registration, an ambiguous environment read and an ownership mismatch in the test namespace. The first two passed their group of 58 checks. The ownership assertion passed separately with a private home on the host. The two full runs were on different revisions. Neither provides a clean full-suite certificate. See [baseline](docs/BASELINE.md) for timings and evidence limits.

**Measured changes.** The Board returned in under two seconds during a ten-second injected delay, down from 10.18 s. A timed-out mod ran again without a second Python suite. Three stamped diagnostic reads cost zero extra runners. One failed-merge investigation used two executions instead of three. The local reviewer now stays on the approved unpriced profile. The pinned benchmark workflow supports comparisons across matching attempts. Six synthetic pairs across three suites produced a 16.67-point fixture gap. Real model quality and dollar savings remain unmeasured for this change.

**Integration and rollback.** 105 new non-merge commits follow fe947ee68f, including 62 from the agents. The agents have contributed 408 integrated changes across 568 paths. Six earlier tips were also accounted for by ancestry with no file changes. See [branch review](docs/LANE_REVIEW.md). Use the change table below with git revert on a fresh branch, newest dependencies first. For pause rollback remove b64100d9bf, 7e1f377de8 and a0cae09bd2 together. Reverting the timers makes recorded holds indefinite. Keep live claims, data and safety controls intact. [Decisions](DECISIONS.md) lists the regression fixes. The next three [milestones](docs/ROADMAP.md) cover rerunning failed checks efficiently, measured model decisions and an unattended Sampo-only trial. [Gaps](GAPS.md) records the remaining work and prerequisites.

## December 16 UTC · Faster admission and stronger evidence through e4e0d625f5

**74 additional checks resolve on 29 open Sampo tasks.** Ten queue or inbox briefs gained 50 positions, with one additional complete selection. The combined verification run shares 13,377 individual tests across 457 briefs, avoiding 106,183 duplicate executions. It is in progress. Manual criteria, deadlines and the exact revision remain separate requirements. No live task was closed.

|Measure|Last complete production day|After these changes|
|---|---:|---|
|Independently verified completions/day|10|Runner held|
|Step p50 / p95|111 / 96,773 ms|No new live steps|
|Tokens per completed / verified task|7,097,751 / 26,261,679|No new completions|
|Tool error / readmission|0.76% / 44.6%|No new live rate|
|Distinct stalled IDs|11|No new live session|

**Measured costs.** The 3,500-task reversed dependency fixture fell from 1,140.20 to 7.40 ms CPU. Forward order rose from 6.60 to 7.63 ms. Batched benchmark setup cut median CPU by 54.5% and wall time by 57.5%. An unchanged revision required one scan over 120 polls. One routing decision now reads history once instead of three times. Fifteen observed trains supplied no priority labels, so priority latency is still unknown. See [baseline](docs/BASELINE.md) for the measurements.

**Local integration.** 62 changes followed 581496d927, including 42 from the agents. Their cumulative 346 commits span 503 paths. The targeted integration groups included 402, 152 and 213 checks with overlap. The scripted handoff now credits one independently verified close after a limit, up from zero. Nine older tips were reconciled through 5564d91d4c without changing the tested tree. The [review](docs/LANE_REVIEW.md) records the evidence and reversal procedure. 519 original refs remain outside, 218 occupied.

**Recovery and next work.** Use the change table below in reverse order on a fresh branch. Revert 88fbd1774f together with 7e4fc32e8c and allow active batches to settle before changing member proof rules. Preserve run and queue data. The next milestones cover remaining acceptance gaps, matched model quality and cost, then an unattended production canary after maintenance. See [roadmap](docs/ROADMAP.md) and [access gaps](GAPS.md).

## December 16 UTC · Shared checks and recovery through f3d477f4e5

**104 additional checks are runnable on 52 open Sampo briefs.** The queue and inbox account for 53 of them across 12 IDs. All named checks for T-6782, T-6789 and T-6796 ran successfully. Two group runs covered 31 newly selectable briefs and avoided 182 repeat executions. Four more briefs now have a full selection. T-8671 alone spans thousands of tests. T-5300 also needs validation on every named template. No completion was written to the held queue.

|Measure|Last complete production day|After these changes|
|---|---:|---|
|Completed and independently verified per day|10|No live day under maintenance|
|Step p50 / p95|111 / 96,773 ms|No new live steps|
|Tokens per completed / verified task|7,097,751 / 26,261,679|No new live denominator|
|Tool error / readmission|0.76% / 44.6%|No new live denominator|
|Distinct stalled IDs|11|No new live session|

**Measured improvements.** Warm guard context fell from 39.038 ms to 0.725 ms median on 3,500 briefs, with p95 down from 49.881 to 1.027 ms. The index writer previously generated a version the reader rejected. The next command performs one merge scan where the trace showed four. Fresh view rebuild CPU fell 62.4% and the visible idle-client measurement fell 19.2%. Immediate cache hits now cost about 0.07 ms more to notice a saved change. A hidden tab stops polling. See the [fixture definitions and limits](docs/BASELINE.md#december-16-utc--cold-checks-and-repeated-work-after-1c597cb919). These measurements establish no new model ability or production rate.

**What shipped locally.** The repair branch contains 61 additional change commits through f3d477f4e5, including 36 from three agents (8 queue, 13 recovery and 15 stalls). Their cumulative contribution is 304 ordinary commits across 439 paths. Seventeen history merges kept the tested tree. Of 528 remaining original refs, 218 have worktrees. The [lane review](docs/LANE_REVIEW.md) explains the disposition of each tip.

* A review can distinguish changes requested, waiting and an exception. Smith names any exemption used for a pass and checks again if the plan withdraws it. A newly added public capability needs default wiring, an explicit opt-in or a documented disposition. The narrow graph cut the direct proof from 20.734 to 1.155 CPU seconds in the agent's comparison. An unused function still cost 20.581 seconds.
* A delayed start records the limiting resource for `sampo lane why-waiting`. A foreground close cannot use another generation's grade. A pending stack tick resumes on interruption. The generation review uses recorded actions. Approximate vector search reduced candidate comparisons by 94.37% on one seeded workload. Its recall on other data is unknown.
* The Board authorizes drawings against each current view before returning even cached images. The detailed view and the Forge renderer remain usable. An installer now updates an established home in place. No installed path, production worker or managed project was changed.

**Verification and rollback.** The prior cold run recorded 28 failing classes. Its targeted follow-ups, including the two integration inventory findings, are detailed in BASELINE.md. The integration run at bfbd2054ba passed 575 tests across 101 classes in 222.0 seconds. The browser group passed 59 tests, and the two acceptance groups passed 289 and 235. Counts overlap. Neither the current full suite nor a production day is certified. For rollback, revert the relevant commits in the table below on a branch, dependents first, and rerun the listed checks. The previous integrated point was 1c597cb919. Keep the CLI status correction with the CLI change. Preserve both vector formats if reverting the cache. History merges themselves changed no file.

The next three [milestones](docs/ROADMAP.md#december-16-utc--shared-verification-and-use-of-delivered-work) cover cheaper proof and 50 more checks, measured model routing per correct repair, then sustained independent delivery after maintenance. The 500/day target remains open.

## December 16 UTC · From intake to verified landing

**105 more acceptance checks are runnable across 53 open Sampo briefs.** Of these, 53 checks belong to 11 tasks in the ordinary queue and inbox. T-6772, T-6773 and T-6787 went from 10 of 24 named positions selectable to 24 of 24. I kept all live statuses and worker claims unchanged. Selection is a prerequisite for verification and does not demonstrate completion. No production throughput or model capability increase was established.

|Production measure|Last complete day|After this pass|
|---|---:|---|
|Completed and independently verified per day|10|No new day while held|
|Step p50 / p95|111 / 96,773 ms|No live steps|
|Tokens per done / per verified ID|7,097,751 / 26,261,679|No new live denominator|
|Tool error / readmission|0.76% / 44.6%|No new live denominator|
|Distinct stalls|11|No new live session|

**Where time was saved.** Selecting three batches on the Sampo snapshot fell from 8.474 to 1.617 seconds (80.9%) with identical results. Of 356 matches, 43 repeated another method. A deliberately incomplete combination stopped before starting the runner. The two-lane front check saved two of six module runs. One confirmed failure boundary avoided bisection. The Board fixture measured 36.2 ms cold and 3.29 ms median warm. See the [measurement details](docs/BASELINE.md#december-16-utc--measured-checks-and-branch-recovery-through-5b78538982). These local savings do not establish a faster production day.

**What changed.** The three agents contributed 47 new ordinary commits (11 queue, 17 recovery and 19 stalls), reaching 268 across 373 files. This pass has 69 new ordinary commits through 5b78538982. Eleven additional history-only merges covered 12 original ref names, leaving 545 outside the build. The [lane review](docs/LANE_REVIEW.md) distinguishes current implementations from old proposals. No occupied checkout or source ref was removed.

* New tasks are classified before duplicate matching. Explicitly accepted folds can be applied with freshness checks and interrupted adoption can resume. GIANT close verifies its constituent merges. Deferrals can be reviewed without automatic disposal. Scripted review, task-addressed notes and handover were exercised in one run.
* [Live landing](docs/live-at-once.md) can check interactions in front and run every omitted check behind. A change that broke an unrelated test landed in the fixture, reverted to its exact parent tree and had no reusable release proof. Four more retry sites retain original failure details. An empty lane test selection now gives no verdict. A release cannot ignore other configured checks by naming a custom suite.
* Hooks pin the selected commit. A damaged import can use a privately recorded immediate parent under narrow conditions. An unavailable evidence checker still blocks completion. A startup handshake binds pilot authority before work starts. Local reboot checkpoints refuse sensitive paths and keep separate project notices. No real service stop, restart, deployment or remote update was performed.
* Board panels now have drawing checks and versioned expectations. The adapter does not expose a new HTTP endpoint. The README and site [proof map](docs/proofs.json) lists 83 distinct tests against 39 README sections and 43 site pages or groups. The map detects missing, stale, malformed and duplicate entries. It checks that tests exist. A passing test can support only the behavior it exercises.

**Verification.** The initial 1,257-test integration run had three failing classes. I fixed two test import-order dependencies and reviewed the exact private fallback and receipt destinations without raising the inventory limit. The map run caught an incorrect class name and an undocumented command. A later map check caught one overlong line. The corrected combined run passed **1,011 tests in 161 classes in 405.0 seconds** at 95803ba8ae. The final Board adapter and integration run passed 111 in 84.8 seconds. Across those runs the 348 distinct newly selected methods and all 313 selected by the three batches were covered, with 90 in common. Additional runs passed 167 retry tests, 86 documentation and supporting tests, 78 pilot and recovery tests and all 160 script tests. Counts overlap. The long cold suite on 2c0028479d predates this work.

**Final checks through 03ce35985d.** All 200 scripted tasks passed independent verification in 305.968 seconds with zero retries, stalls or false completions. This took 13.1% longer than the previous 270.432 seconds under different concurrent test load. No live model ran. The native run had 73 passes and three skips. A failed launch now retains the reason and timeout for the next attempt (153 tests passed). Staged release now keeps the full suite owed across an override and reuses actual front checks only for the verified final tree (134 tests passed).

**Remaining work.** Of 3,641 open IDs, 650 have a named selection for every row, 1,940 have no acceptance rows and 1,275 named requests still fail discovery. [The next three milestones](docs/ROADMAP.md#december-16-utc--verification-from-intake-through-release) cover the next 50 missing checks and safe branch recovery, matched model cost per correct repair, and sustained delivery against the 500/day target. [Gaps](GAPS.md) covers the outstanding operating evidence.

**Rollback.** Use the per-commit rows below from newest to oldest on a fresh repair branch. Revert only the affected content and rerun the named checks. For a whole-batch comparison branch at c1d503d33e. A revert does not remove ancestry. No main history changed.

## December 16 UTC · Open work, measured review and reliable delivery

**122 missing checks now select real tests on 54 Sampo briefs.** I compared a716bd2a13 and fa388631ec across 3,641 open IDs, including 2,142 missed by the ordinary queue and inbox view. Those restored checks match 1,098 methods with 379 distinct names. No existing selection disappeared. T-6774 through T-6778, T-6785 and T-6786 now have 55 of 55 named acceptance positions selectable, up from 17. This counts diagnostic coverage. No production task was marked complete or taken from a suspended agent.

|Live measure|Last complete day|After this pass|
|---|---:|---|
|Completed and independently verified per day|10|No new day while held|
|Step p50 / p95|111 / 96,773 ms|No live steps|
|Tokens per done / per verified|7,097,751 / 26,261,679|No new live denominator|
|Tool errors / readmissions|0.76% / 44.6%|No new live denominator|
|Distinct stalls|11|No new live session|

* The three agents contributed 39 new commits since a716bd2a13 (12 on the queue, 15 on recovery and 12 on stalls). I added 29, bringing the batch to 68 new non-merge commits before documentation. The agents have contributed 221 distinct ordinary commits across 313 paths since 93a5dae993. Eight history-only merges reconciled nine earlier commits, including two refs pointing at one tip. [Lane review](docs/LANE_REVIEW.md) records the parent and matching changes. **557** original branch tips remain outside this history.
* **The cheaper path depends on the job.** Model calls now screen purposes and avoid automatic paid fallback. Local search requires sufficient spare capacity and paired outcome evidence. Holdout comparisons include matched reference tasks only. A generated card must pass its own verification. Both staged art variants must pass the required render checks. An automatic steward refresh waits for 20 verified closes by default, runs at nice 19, obeys resource limits and stops after three failed attempts.
* **Second opinions can catch errors and create others.** The [local trial](docs/LOCAL_EVAL.md) measured a balanced prompt on new cases. It took the 4B reviewer from 10/16 to 13/16 correct and the 9B from 10/16 to 12/16. The combined false approvals fell from nine to two. Tokens rose from 9,251 to 13,396. Both models fit on the GPU but available host RAM dipped below 8 GiB. Additional opinions now check pressure and reserve 8 GiB. Use one profile or `--no-council` to avoid the extra calls. This trial gives no comparison with a frontier model and no estimate of full coding accuracy.
* **Coordination.** `sampo hand` records who received, read and took each hand-off. Only successful runner launches take one. Delivery retries retain the original ID. A failed final save still relies on the prior message being in the 500-entry local history. Task-addressed mail is project scoped and only acknowledged once a complete local turn included it. A guard cannot consume it. Plain session addresses still use a global namespace.
* **Performance.** A 1 MiB post-hook case used 69.7% less warm decode-path time. The paired end-to-end trial on a716bd2a13 versus 70a36a1ed6 took 138.283 versus 139.079 seconds for 100 scripted tasks each. That is 0.58% slower. There is no measured whole-pipeline acceleration. [Baseline](docs/BASELINE.md) separates CPU from elapsed time. The 100-agent forecast is a load projection and grants no concurrency.
* **Verification.** The first broad runs caught the isolated forecast import, two unclassified training variables, the private intake path and then a receipt path. I corrected all four causes without raising a privacy limit. [Local results](docs/local-council-20261216.csv) include even the failed prompt variant. On b6c7f873da, **1,438 tests in 251 classes passed** in 416.3 seconds. This includes all 379 distinct newly selected methods. All 158 script tests and 20 offline native parity checks passed. The [unattended scripted trial](docs/BASELINE.md#final-unattended-cli-exercise-on-b6c7f873da) passed 200/200 in 270.432 seconds, with no retries, stalls, unmatched launches, final blocks or false closes. The 500 scripted executions across old and new builds are repeated fixtures and carry no production credit. The long cold run on 2c0028479d had finished 1,667 of 5,048 classes by 08:59 UTC and is a separate earlier snapshot. Its result cannot certify this build.

**Remaining work.** In the queue plus inbox, 398 named requests still fail selection including 261 missing-module requests on 42 briefs. There are 421 other or unsupported requests and 1,107 IDs without acceptance rows. Across all open briefs there are 1,380 unresolved named requests, 2,770 unsupported positions and 1,940 IDs without rows. T-5111 still imports the common hook path to preserve bookkeeping and the security finding sweep. T-5101 remains conservative when function coverage is incomplete. The next three [milestones](docs/ROADMAP.md) are to reconcile expensive checks and branches, measure real paired repairs by cost per verified patch and demonstrate sustained production delivery after the hold. The [remaining prerequisites](GAPS.md) include a real cohort.

For rollback, use the per-commit table below in reverse dependency order on a new repair branch, beginning with b6c7f873da for the latest model policy. Inspect the diff and run the named tests before integration. To compare the whole batch without touching suspended work, create a separate branch from a716bd2a13. The eight new ancestry-only merges cannot be undone by reverting file content. No main history changed.

## December 16 UTC · One pass over Sampo's queue and retained work

**45 more checks now resolve on 12 queued tasks.** I compared the same 1,499 Sampo records at 2c0028479d and a4a87695e6. Of 657 matches for the recovered commands, 438 were distinct, and the combined run covered all 438. The full snapshot moved from 639 to 684 selected checks and from 361 to 319 checks referencing missing modules. The scan grew from 7.64 to 9.77 seconds. See [the baseline](docs/BASELINE.md#december-16-utc--measured-recovery-on-a4a87695e6). Discovery and diagnostic results do not change live task status.

|Live measure|Last complete day|After the pass|
|---|---:|---|
|Verified deliveries/day|10|Held, no new day|
|Step latency p50 / p95|111 / 96,773 ms|No live steps|
|Tokens per done / per verified ID|7,097,751 / 26,261,679|No live denominator|
|Explicit tool error / readmission|0.76% / 44.6%|No live denominator|
|Distinct stalls|11|No new session observed|

* The three agents produced 24 more tested commits, 13 from queue, seven from recovery and four from the stall review. The cumulative count is 182 distinct ordinary commits across 217 paths. This pass contains 37 new ordinary implementation commits plus 18 previously applied objects in [ten history-only merges](docs/LANE_REVIEW.md#december-16-utc--exact-changes-through-a4a87695e6). Unmerged original refs fell from 579 to 566, excluding temporary repair branches. All branches and active checkouts remain intact.
* At a4a87695e6 **702 tests passed in 145.3 seconds**. The previous 651-test run failed the environment inventory on the disk grant. Tests and legacy verification paths now discard that grant. The 412-test branch review passed on 1bcc38ab0c, and 149 supporting script tests passed. Counts across runs overlap. An older unfiltered run on 2c0028479d is still pending. No full-suite pass is claimed for this revision.
* The [scripted CLI trial](docs/BASELINE.md#comparable-scripted-dispatch-at-width-three) passed 100/100 in 135.087 seconds with zero stalls, retries, unresolved blocks or unmatched launches. Each committed file was checked independently. This was 3.5% slower than the earlier 130.538-second trial. The machine was also testing other code. No production speedup follows from this result.
* The [batch analysis](docs/run-batch-ab.md) found 13.09 historical builder minutes per credited batch task versus 48.39 for singles. At three workers, even the former exceeds the 8.64 minutes available at 500/day. Opt-in grouping shared one builder across two eligible fixture tasks, while requiring individual proof. No token savings or live A/B result is established.
* Cold Ollama generation reached 177.122 tokens/s on Qwen3.5 4B and 120.641 on 9B. Loading consumed roughly nine tenths of each short request. Both models individually fit entirely in VRAM. The smaller model was 46.8% faster at generation. There is no comparable held-out evidence to promote it. [The new commands](docs/SMALLER.md) expose that gap. A planner can supply a protected, initially failing Python case. Matched first-green rates for existing serial search keep incomplete observations out of the denominator.
* Additional fixes distinguish new pilot errors from repeated polls, recognize the current builder on relaunch, cap optional disk recovery and keep router totals accurate after display limits. At 07:45 UTC all 235 held processes were stopped, using 6,572.7 MiB of private RAM with 21,874.7 MiB available on the host. The deployment and local-model switches stayed unchanged.

Newly selectable requests by Sampo host are T-13178 (9), T-8328 (8), T-6786 (6), T-6730 (5), T-6671 (4), T-6731 and T-6788 (3 each), T-6721 and T-6787 (2 each), T-13601, T-13602 and T-6733 (1 each). Some hosts have further checks. The [next three milestones](docs/ROADMAP.md#december-16-utc--recoverable-verification-and-measured-local-work) are restoring verification, comparing planner and worker quality on matched tasks, and measuring sustained delivery. See [remaining gaps](GAPS.md#december-16-utc--remaining-after-a4a87695e6). For a complete rollback comparison create a recovery branch at 2c0028479d. For individual content changes use the rollback table in reverse order. The ten unchanged-tree merges affect only history.

## December 16 UTC · Queue, model and release recovery

**The new preflight can identify 361 broken checks on 54 tasks before spending a worker slot.** The actual test runner confirmed all 361 missing targets. No runnable criterion in the snapshot was excluded. The recovered code resolved 23 more named requests, from 616 to 639. Only 173 of 1,499 distinct entries have a test selection for every acceptance row. There are 501 unresolved requests and 421 without a supported command. Another 1,107 entries have no acceptance rows. The [coverage table](docs/BASELINE.md#december-16-utc--recovered-checks-and-local-model-routing) separates tasks, requests and methods.

The two agents contributed 158 ordinary commits across 188 paths in the repair, including nine more since 62e06dc8f5. Both finished their assigned changes. T-6666 is integrated, with all eight acceptance selections now discoverable. The retained T-8288, T-8403, T-6821 and T-6682 tips contributed compatible pieces. There are still **579** original local refs outside the build. This pass left the queue and inbox untouched. No task was marked done from discovery or a shared run.

* Smith can use an unambiguous plan response directly. One scripted plan now takes one answer. An opted-in search can save an earlier failed edit within its remaining limits. Paired outcomes can inform the thinking choice. Four eligible requests stopped being rejected, and two blocked planner calls now leave zero attempted-work records. These are behavior checks on fixtures. Frontier-level performance and lower live spend remain unproven.
* A successful worker launch consumes its exact priority request. Failure to save metadata warns the supervisor and can leave the hint pending. A crash after a release pin change can be reconciled by the next authorized writer. The watchdog checks the actual promotion record. The gate keeps the failing run's exception and marks a cut visibly.
* The combined run at ce6dcfacae failed one presentation check. After the correction, **645 tests passed in 118.1 seconds** at 6ee4a5d822. A complementary 166 queue-selected tests passed on ce6dcfacae in 120.9 seconds. The tooling group passed 145 tests. These are targeted runs. The complete cold repository suite is outstanding.
* As of 06:56 UTC the held group of 235 processes accounted for 6,572.7 MiB private with 21,572.8 MiB available on the host. There is no live after-day. The last complete day measured 10 verified deliveries, 111 / 96,773 ms step p50 / p95, 7,097,751 tokens per done ID, 0.76% timed tool errors, 44.6% readmissions and 11 stalled IDs. No new daily delivery rate or claim of 500 per day follows from isolated tests.

The [next three milestones](docs/ROADMAP.md#december-16-utc--recovered-routing-and-gate-diagnostics) are to restore missing checks, compare models on identical work and demonstrate reliable daily delivery. To back out this batch, use the rollback table in reverse order on a repair branch. Run the listed checks before integration. Never discard a pending ledger append.

## December 16 UTC · Verified replay and shared discovery

**A copied Sampo task reached strong completion through the full close path.** T-11985 took 947.80 seconds on b5f15f2e80. The earlier failed attempt took 1,724.59 seconds. That is 45.0% less elapsed time with a different result and selection. The linked Python checks ran 4,204 tests with nine cached. The UI and final invariant checks passed. There were no waived criteria. The disposable copy includes one additional regression path in scope and the original project ID pinned to the private checkout. The live brief is unchanged.

At 3bbd46afd9, 149 ordinary commits from the two repair agents are integrated across 179 paths. This excludes their explicit merge commits. T-3913, T-8453 and T-14439 are now ancestors, leaving 580 original local refs outside the build. No branches were deleted. Of the 1,499 distinct queue and inbox IDs, 172 have a named runner selection for every criterion and 1,107 have no acceptance rows. A combined scan found 15,211 distinct methods across 73,076 matches. That is a potential saving of **57,865 duplicate selections**. None of those selections establishes task completion. [Detailed measurements and limits](docs/BASELINE.md#december-16-utc--shared-run-and-a-verified-task-replay) include the separate 6,877-method run and the retests of all 14 classes that failed in the previous full suite. A clean full-suite run on this build is outstanding.

The final integrated batch passed 266 tests across 34 classes in 94.4 s. T-14439 protects against excusing a different failure on the parent and T-13502 supports explicit credit for an unnamed first-parent commit on the verified integration line. The original T-5007 and T-13502 tips remain outside the build. Their incompatible shortcuts were excluded.

The speculative plan checkout median fell from 872.4 to 31.9 ms. A synthetic 200 ms admission limit now stops at 200 ms instead of waiting up to 30 s. Three false stale audits in the induced merge race became zero in two stressed repeats. Historical builder evidence now covers 4,095 first finishes instead of 36 in a fixed tail. The three recorded local tasks cannot establish parity with any frontier model.

|Live measure|Full day before maintenance|After the repairs|
|---|---:|---|
|Verified deliveries per day|10|No live day under the hold|
|Step p50 / p95|111 / 96,773 ms|No live steps|
|Tokens per done / per verified ID|7,097,751 / 26,261,679|No new live delivery|
|Explicit tool error / readmission rate|0.76% / 44.6%|No live denominator|
|Distinct stalls|11|No live session observed|

The [next three milestones](docs/ROADMAP.md#december-16-utc--one-pass-discovery-delivered) are landed-task recovery, comparable model quality and cost on scoped work, and sustained delivery after the hold. The rollback table lists the tested first-parent changes. Use reverse order on a repair branch and check it before integration.

## December 16 UTC · One pass over repeated requests

At b5f15f2e80 the two agents have **130 distinct commits integrated** across 165 paths. There are still 681 queue entries and 818 open inbox captures in the paused Sampo snapshot, with 583 original refs outside the build. No live status changes were counted. The last measured live day had ten verified deliveries. A new live rate, token cost per actual delivery and latency distribution remain unmeasured during the hold.

* The [queue diagnostic](docs/ROADMAP.md#december-16-utc--delivery-verification) resolves 178 named checks from 68 of 85 merged tasks. Only 62 have every criterion represented. Sharing exact methods removes 4,237 duplicate matches out of 11,131 (38.1%). In a three-request trial it ran 20 tests once instead of 60. All passed. Explicit deadlines and commands outside the allowlist need their own verification.
* T-11985's original composite failed after 1,670.8 s. On b2166f8fa2 the full linked command passed in 917.6 s, **45.1% less elapsed time**. Five acceptance tests ran. Python ran 4,179 linked tests with five cached, the offline UI check passed, and 22 final repository checks passed. The attempt remained active at 967.79 s because the last lookup used the disposable checkout's project ID. This finding is specific to our test setup. Scope was widened by one test file only in the copy.
* The [ledger replay](docs/BASELINE.md#december-16-utc--merged-work-inbox-and-repeated-checks) reduces age-only park writes from 2,600 to 625. A 25-line burst needs one save. A missing UI runner is refused before Python starts. The new `sampo steward stall --json` pipeline field flags delayed landings, parks whose blockers closed and repeated idle stops.
* The queue and recovery work now checks step coverage again at initial focus, preserves every step and criterion in oversized batch splits, verifies prediction ownership under lock, and rechecks deferred proof when a sibling moves the tree. Three combined selections passed 102, 155 and 200 tests. All 143 maintenance tests passed. These sets overlap. The earlier cold run still has 14 failing classes on its original revision.

The [next three releases](docs/ROADMAP.md#december-16-utc--delivery-verification) cover backlog reconciliation, comparable local model quality and cost, and sustained verified throughput. The rollback table below includes each integration commit. No equivalence to a frontier model has been established.

## December 16 UTC · Fewer repeat checks and safer branch recovery

At da3c3b5090, three more retained branches have been integrated in full and **583 original local refs** remain outside the build. The two agents have 105 distinct commits integrated, 20 more than at 1e7252a12c. There are still 681 queued and 818 inbox IDs in the paused state. A later join found no shared ID. No live closures were recorded in this interval.

* A rebuilt Sampo map reduced the standing set from **287 to 281 modules**. A fastmerge.py change stopped selecting the six Smith scenarios through the standing and map paths. Changes to Smith, the CLI and the models module still selected all six. Running those modules directly passed all 117 tests in 204.3 s at width two. This is the cost of executing the group in that trial. Overall latency and daily throughput need a separate measurement.
* Repeated task updates went from three writes, exports and refreshes each to zero. A three-entry cache trace used four reviews instead of five. Two evidence failures produced two blockers instead of four. Neither the underlying errors nor the gate were waived.
* An isolated T-10453 attempt took 1,170.82 s and failed. Seven fixture failures were reproduced and repaired. One separate intermittent cached review failure remains in GAPS.md. No claim of a complete live close or model capability gain follows from these checks.

The next three milestones remain verification backlog reconciliation, matched model quality and cost measurement, and sustained unattended throughput. See [the roadmap](docs/ROADMAP.md) and [branch review](docs/LANE_REVIEW.md).

## December 16 UTC · Cost limits and close failures

At 94787d7c08 the two agent branches contributed **85 commits** across 133 files. The latest [branch census](docs/LANE_REVIEW.md#december-16-utc--branch-census-at-94787d7c08) found 23 clean changes, 562 conflicts and one unchanged tree with separate work in its checkout. Reviewed ports leave the other work on those branches intact.

* A private T-11985 finish failed in **1,202.65 seconds** despite five green acceptance tests. Two long runs consumed 1,155.3 s. The latest code attempts that slow command once, and records separate attempt data on quick retries. This is a tested policy change. The historic 17.2 h for 70 slow failures includes first attempts.
* Four stale checks were repaired. The fifth failure was a census timeout. A same-input scan fell from **28.76 to 20.75 s** (28% faster by elapsed time). The instrumented link phase fell from **3.204 to 0.639 s** (80% less time). See [counts and limitations](docs/BASELINE.md#december-16-utc--failed-closes-and-test-discovery).
* Three integration groups passed 133, 273 and 192 tests on successive builds. The census and wiring group passed all 47 tests, including two real consecutive census captures. These counts overlap. The [operator controls](docs/SAMPO_MAP.md#december-16-utc--operator-controls-and-checks) include opt-in spending limits, a bounded lead brief and memory checks. No production caps or model choices changed.
* Production remains paused. A new receipt, a sustained unattended day and any comparison to frontier models require separate evidence. The [next three milestones](docs/ROADMAP.md#december-16-utc--status-after-the-real-queue-replay) define those tests.

## December 16 UTC · Real queue replay and proof checks

The two Astra agents have 67 distinct commits in 7c8c0f58a7, up 29 since the last checkpoint. That counts commits made on their two branches and now reachable from the repair branch, without counting merges. I also integrated foreman/T-8296 and corrected its caller. See the [queue evidence](docs/LANE_REVIEW.md#december-16-utc--acceptance-replay) and [timings](docs/BASELINE.md#december-16-utc--replaying-real-sampo-work).

* Replaying 32 acceptance selectors for 18 actual Sampo tasks saved 130 of 563 executions (23%). All 433 distinct cases passed in 200.7 seconds. Ten previews were ready to start full checks. Eight still needed evidence, documentation or another fix.
* Filtering 17,771 tracked mirror paths in one operation brought one Git proof calculation from about 11.2 s to 47 ms with the same hash. A single T-12311 preview fell from 39.413 to 19.779 s (50%). A checked command that is now red can no longer borrow a different command's success.
* Four combined integration groups passed 451, 276, 293 and 264 tests on successive builds. They overlap. The last group took 128.6 s. An additional 135 pipeline tests passed. This is separate from the cold suite running on an earlier revision.
* Of 681 main queue entries, 85 have landed code. The inbox contains 818 IDs. No production tasks closed under suspension, and the 500 verified deliveries per day goal remains unproven. The last full baseline was 10 per day. There is no new production estimate for latency, tokens, errors, retries or stalls.

## December 16 UTC · Two agents, queue control and verification cost

The two additional Astra agents contributed **38 distinct commits** across 90 file paths through f4faf3cb96, including four in this batch. The [branch history](docs/LANE_REVIEW.md#december-16-utc--astra-contribution-count) breaks down the 20 queue commits and 18 recovery commits. These snapshots overlap earlier progress reports. Zero live tasks closed during the hold.

|Measured change|Before|After|
|---|---:|---:|
|Quick-merge schedule with an existing successful marker, median|11.054 s|0.026 s|
|Git calls for the same newest 32 candidates|459|32|
|Repeated overdue-merge warning p50 / p95|53.319 / 68.039 ms|0.049 / 0.064 ms|
|False cache hits in three changed test environments|3|0|
|Stale conflict settlements in two race tests|2|0|
|Ordinary task filings against a ten-task budget|11|10|
|Repeated missing-branch warnings in the fixture|65|0|

The [measurement details](docs/BASELINE.md#december-16-utc--queue-growth-cache-reuse-and-postmerge-cost) distinguish real inputs from injected conditions. The project had no successful shape marker at the time of measurement. The marked scheduling case simulates the next checks. The read cost for an unmarked decision stayed at one scan. Queue fixes also drain five repeat concerns over two passes, and a pending commit no longer proceeds with an invalid changelog draft.

The corrected environment change passed 364 tests after I reverted an earlier version that failed two wider checks. The quick-merge suite passed 103 tests. The combined candidate passed 323 integration tests. The [three-worker smoke check](docs/BASELINE.md#three-worker-pipeline-smoke-check) verified all 100 scripted tasks in 130.538 seconds with zero stalls or retries. The older full run at 4f3d65d0bb was active at 03:32 UTC and had completed 1,118 of 4,965 classes. Verification of the final build, comparative model quality and sustained live delivery remain open. The hold is unchanged.

## December 16 UTC · Worker handoff and wider verification

Since 8dcb6ed9c8, 12 code and test commits through 7caee5b0a9 and two merges cover both Astra agents' changes and my follow-up. I left the live sessions suspended, task records intact and managed projects alone. No claim of 500 verified production tasks per day follows from these checks. The earlier live baseline is 10. The paused queue still has 681 entries and the inbox has 818 captures. A later comparison of those two ID sets found 1,499 distinct entries.

* [Worker inputs](docs/BASELINE.md#december-16-utc--what-reaches-a-worker) now include every verification command inline for 856 of 1,442 briefs, up from 104. Partial commands fell from 1,177 to zero. Smith sees all assigned paths on 1,074 of 1,221 scoped briefs, up from 123. The other 147 have a lookup. CLI transfer fell 53% and the model receives about 183 extra bytes of assignment context per task.
* [Local quality](docs/LOCAL_EVAL.md#december-16-utc--constrained-insertions-and-wider-checks) on four historical edits went from one passing 9B repair to three. The stronger gate rejected a fourth, apparently successful repair. Warm model tokens per passing repair fell from 1,318 to 479. The 4B comparison tied on the narrower tests. Model routing remains unchanged pending fresh tasks.
* Reloading a no-test warning for a command containing a comma now preserves the disqualification. The regression went from one false green to zero. The live scan found no such current warning. Unbalanced historical command fragments fell from 88 to 27. The worker suppresses unsafe fragments.
* Missing audits no longer monopolize background retry capacity. A fixture needed one scratch checkout in place of two. Project usage excludes sibling sessions and counts a tagged paid rival once. Unmatched usage remains a cost gap. The work addresses T-13309, T-10268, T-10885 and portions of T-9328 and T-14172. No task was marked delivered from a test fixture.

Verification included 146 scheduler tests, 313 Smith and CLI tests, 289 combined audit and usage checks, 219 command and scheduler tests and 135 maintenance tests. These overlap. At 03:13 UTC the older 4f3d65d0bb cold run was still underway with 730 of 4,965 classes through the runner. It does not cover this batch. The [next milestones](docs/ROADMAP.md) remain verification of the integrated build, independent quality and cost comparisons, then sustained unattended throughput under the machine's resource limits. [Remaining checks](GAPS.md) cover the hold, cache upgrade and cold suite.

## December 16 UTC · Worker command follow-up

The two additional Astra agents finished their portions of the integration below. I followed up on two user inbox reports in the paused Sampo project. The [worker check replay](docs/BASELINE.md#december-16-utc--worker-test-commands) reproduced the runner refusal in T-5015. The current runner passed. The worker now checks both file and environment restrictions before recommending a focused test. A blocked worker is directed to leave the task open for lead review.

* Cold checks of the same test command fell from 814 to 489 ms at p50 and from 872 to 540 ms at p95. There were 21 samples per revision. The existing warm verdict cache already made repeat checks cheap.
* The [optional lane screen](docs/LANE_REVIEW.md#december-16-utc--test-runner-compatibility) flagged 506 of 754 committed runners for review in 10.0 seconds. These are registered worktrees, including historical ones. A flag does not establish that a live task is blocked.
* The earlier advice patch passed 984 tests. The final worker and guard selection passed 457. All 131 maintenance tests passed. The cold suite on 4f3d65d0bb is separate. Live throughput, model quality and production costs remain unverified after repair. No queue entry was closed on this evidence.

## December 16 UTC · Integration checkpoint

Since d2e03d598f the candidate through b791401932 contains 34 ordinary commits and four merges. Two additional Astra agents contributed 13 of the ordinary commits. The first-parent history in the 24 hours ending 02:25 UTC includes 741 ordinary commits and 72 merges. That includes documentation and tests. No live tasks closed during this work.

* [File hints](docs/LOCAL_EVAL.md#december-16--test-imports-in-nested-packages) covered a changed implementation in the first two suggestions for 199 of 216 historical cases, up from 103. All 96 additional hits came from nested packages. This uses no model tokens. Code correctness requires separate testing.
* [Recall](docs/BASELINE.md#december-16-utc--reviewing-the-factory-and-testing-recall) found five prior fixes across 681 lookups, up from zero. The whole replay fell from 8.53 to 7.29 seconds including a 1.20-second cold lookup. The benefit depends on reuse. There is no evidence yet that a suggestion helps the next fix pass.
* [Acceptance](docs/BASELINE.md#december-16-utc--candidate-replay-and-remaining-proof) now has targeted passing evidence for all 25 previously failing classes. The cold run on 4f3d65d0bb is still in progress. [Factory approval](GAPS.md#december-16-utc--local-factory-review-completed) is still required for a protected merge.
* The two-worker scripted trial verified 500 of 500 tasks in 638.776 seconds, within half a second of the prior 638.368. It had zero retries, stalls or unproved closes. This trial excludes inference.
* The live baseline remains 10 verified tasks on the last live day. Reaching 500 in a day needs 50 times that output with full checks. The held backlog and live measurements below are unchanged.

## Last 24 hours through December 16 at 00:45 UTC

**The recovery milestone is in the local build. Production throughput is still unmeasured after repair.** The baseline was 10 verified deliveries on the last live day. A target of 500 per day requires 50 times that rate. The two-worker repeat completed 500 scripted jobs in 638.368 seconds with no stalls, retries or unproved closes. That was 3.6% slower than its previous repeat under different load. Neither run included inference.

|What changed|Before|After|Scope|
|---|---:|---:|---|
|Selecting work for two planning slots|847.743 ms|11.899 ms|Queue replay|
|Selecting a worker with a slow close|253.747 ms|1.946 ms|Simulated 250 ms close|
|Large task planning|10 calls|3 calls|Five rounds with reusable sections|
|4B exact file selection|2/13|9/13|13,512 to 5,040 tokens in an offline experiment|
|Distinct failing classes in full suites|184/4,807|27/4,889|Environment and suite also changed|

The existing CPU ranking selected 10 of 13 file sets without model calls. The 9B shortcut produced more extra files. Keep routing unchanged. The [full-suite comparison](docs/BASELINE.md#december-16-utc--last-24-hours-of-maintenance) includes 22 later targeted passes and five unresolved checks. See the later checkpoint below for the next full run's results.

The held project has 3,641 open tasks, including 132 blocked. The main queue shows 681 entries, the inbox 818 captured requests. The 587 remaining unmerged local branches include interrupted, duplicated and conflicting work. Do not sum these counts or infer a time to finish. The next [three milestones](docs/ROADMAP.md) are clearing the verification backlog, demonstrating lower cost at matched quality, and an unattended production trial. A complete daily measurement requires at least 24 hours after the hold ends.

## Earlier local checkpoints

* At 4f3d65d0bb the latest 24 ordinary commits and three checked merges include 12 ordinary commits from the two additional Astra workers. Zero live tasks closed during this batch. In the 24 hours through 02:02 UTC the build branch's first-parent history plus this candidate has 745 ordinary commits and 71 merges. These counts include recovered work, tests and documentation.
* [Proof accounting](docs/BASELINE.md#december-16-utc--explaining-the-proof-gap) found 27 verified deliveries of 244 distinct done IDs in the last live week. Of the other 217, 134 lacked a current close gate, 42 had a weaker close, 27 had a later edit and 14 a later refusal. Some older events lack the fields used today. No historical status was changed.
* [Planning checks](docs/BASELINE.md#december-16-utc--contract-coverage-and-planning-cost) exposed five more incomplete plans. At 8K the 300-plan replay went from 46 to 62 calls, with 6.1% less estimated input overall and zero groups short of the new estimated reply allowance. Routine startup text shrank from 260 to 98 bytes. No model was called in these checks.
* [Cold suite](docs/BASELINE.md#december-16-utc--cold-suite-and-follow-up) at bb44548c59 finished 31,709 tests with 25 failing classes. Later, 24 had passing targeted evidence. A new 4,965-class run started at 02:02 UTC at 4f3d65d0bb. Keep its result separate from subsequent edits. All 129 maintenance tests passed.


* Two additional Astra workers contributed 15 of the 24 non-merge changes since 93a5dae993 through 6dc5e152ab. The [branch review](docs/LANE_REVIEW.md#december-16-utc--two-assistants-and-interrupted-work) records the recovered work and exclusions. Zero live tasks were closed during this batch.
* The [inbox replay](docs/BASELINE.md#december-16-utc--inbox-selection-and-local-recovery) reduced the first sweep of 818 items from 3.86 to 1.48 seconds. Both repeat measurements were slower. Two partial requests reached the planned state with their checks intact. The serial handoff counted only a verified close from its own worker.
* The cost ledger now records a simulated $0.20 tower job at $0.20 instead of $0.45. Fixes for native Ollama replies, custom ports and Smith write arguments passed 171 combined checks. Claude worker settings and expiry advisories have offline coverage. Savings and quality on a production wave are still unknown.

* [Queue evidence](docs/BASELINE.md#december-16-utc--delivered-work-and-intake) reduced the baseline week's qualifying count from 624 close records to 27 distinct verified deliveries. The new command `sampo runway` uses that rule. The strict backlog check now starts screening for closely matching discoveries after four in a day. The earlier threshold was 90.
* CI fixes now use the recorded failure cause. One old trial key represented 18 distinct causes. Muted alerts can no longer overwrite a joined brief's cause. The combined CI and backlog selection passed 138 tests. All 127 maintenance tests passed.

* [File selection](docs/LOCAL_EVAL.md#december-16--selecting-the-implementation-by-number) was most accurate with the existing test-method ranking at 10 exact file sets of 13 with zero model tokens. Shorter requests reduced 4B tokens from 13,512 to 5,040 and raised exact selections from two to nine. The 9B variant selected more extra files. Both experiments remain offline.
* The train could restore another worktree's edits or drop a different stash when the shared list moved. Three regressions reproduced in temporary repositories. The repair passed 59 checks. Some restored edits now keep a named backup for safety, as described in [DECISIONS.md](DECISIONS.md).

* [Wave 3](docs/WAVE3_OUTCOMES.md) had two aborted launches. Of 40 numbered lanes, 23 had no recorded start. Twelve workers were interrupted after 1,943,379 tokens. One self report contradicted its assignment. The offline report accounts for each lane. No task was closed from those claims.
* [Station history](docs/BASELINE.md#december-16-utc--router-and-batch-history) now covers five stations and distinguishes missing measurements, incomplete runs and failures. The parser recognized 20,934 archived router attempts previously absent from this view. The 127 Python checks and 275 offline UI tests passed. Four UI timeouts and then one recurred during CPU throttling. The unchanged checks passed in 17.46 s when the limit lifted.

* [Ledger recovery](docs/BASELINE.md#december-15-utc--ledger-verification) now reaches all 1,028,045 records. One 12-byte fragment still lacks independent evidence. Verification reports exit 3 and the exact location. No history was edited. Median full scan time fell 12.1%, from 4.388 to 3.855 seconds.
* Incorporated the eleven commits on foreman/T-14384 after testing the combined tree. Added protection against a stalled write, unintended rollback of a concurrent append and malformed acknowledgments. Final focused run passed 139 checks.

* [Local planning](docs/BASELINE.md#december-15--consolidated-requests-and-local-batch-size) now shows every member ID in 330 consolidated requests. The planner found candidate material for 85 of 166 blocked requests, up from seven. Two optimizations cut the richer preparation pass from 5.29 s to 2.74 s without changing the output.
* In a 283-task input replay, adaptive grouping eliminated 120 context deferrals at 4K. It cost 21.1% more estimated input than preparing the oversized batches. At 8K the additional input was 1.6%, at 16K zero. There is no measured improvement in model correctness or completed work from this replay. The full check remains on the earlier snapshot.

* [Queue and close verification](docs/BASELINE.md#december-15--pool-holds-and-merge-verification) passed 113 focused checks. Two fixture tasks closed on the train's pass with no extra full check. A newer incomplete result now forces both linked tests to run. Both passing and failing receipts survived 4,000 intervening events. On the frozen ledger, lookup fell from 7.08–11.14 ms to 5.90 ms.
* The pool now identifies why work waits and which cases need a person. Six scope updates in a batch required 83% fewer view renders in a fixture. On the stopped queue, no unscoped small or medium plan had an unambiguous automatic file selection. That limits how quickly increasing model capacity can help.

* [Small model repair](docs/BASELINE.md#december-15--small-model-repair-and-spending-admission) now checks an alternative before overwriting the source after two matching failures. A scripted repair passed in round two where the older version still failed entering round three. Four builder contract excerpts used 50.8% fewer estimated tokens.
* Three simulated over-budget launches now wait. Configured local models keep their discount in mixed CLI receipts. The accounting changes preserve historical data and leave 9,923 December entries without a known amount. The latest checks use isolated fixtures. A full run on the earlier bb44548c59 snapshot is still in progress.

* [Candidate checks](docs/BASELINE.md#december-15--candidate-decisions-and-their-costs) now disqualify incomplete builds. A scripted search that repeated one bad edit used three proposals and one verifier run, down from eight of each. In a separate two-bug fixture, Smith combined two partial edits and passed 2/2 checks, up from 1/2 on either edit.
* The cost comparison now includes matched fixer sessions and local card steps. The autonomy report distinguishes blocked questions from messages that reached a user. The earlier full verification job stopped at 1,523 of 4,922 classes. Its replacement runs in a separate disposable copy pinned at bb44548c59.

* [Spend limits and recovery](docs/BASELINE.md#december-15--spend-limits-and-recovery) now include $347.48 missed by the old October 1–December 15 contract query. The last two days take 11.63 ms to sum, down from 83.56 ms. The complete historical window takes 279.21 ms, up from 93.49 ms. This corrects the recorded balance. Actual billed cost remains uncertain.
* Paid idea jobs reserve a share of the group budget. Tagged jobs respect operator limits. Recovery distinguishes completed builder charges, timed-out judge estimates and missing amounts.

* [Worker costs](docs/BASELINE.md#december-15--repeated-plans-and-worker-outcomes) now show repeat plans, estimated charges, missing prices and unknown outcomes. Sampo logged 4,816 planner entries against 451 tasks in 14 local days, including 4,572 on December 9–10. Earlier entries cannot distinguish a changed task from a retry.
* [Source retrieval](docs/LOCAL_EVAL.md#december-15--source-retrieval) kept the deployed ranking after checking implementation hits in the first five files on 24 historical repairs. The best new CPU methods reached 3 of 24 on mixed files. The existing ordering reached 17.

* [Idea generation and selection](docs/BASELINE.md#december-15--idea-generation-and-selection) passed 294 checks together. Warm status on 88,551 records fell from 3.337 s to 85 ms. A settled 20,000-record pass fell from 2.55 s to 0.70 s median. A local outage now schedules 90 s of waiting before escalation, down from 450 s. These measurements cover internal processing only.
* The new wording rules would admit 2,270 existing Sampo ideas for screening in a replay. Keep the first real run bounded and inspect its demand before widening. No records were advanced and no tasks were closed.

* [Builder and reviewer context](docs/BASELINE.md#december-15--builder-context-and-return-cost) now points to the correct source lines and puts requested helpers first. In a second set of 96 briefs the suggestions included 165 of 167 named functions, up from 7. The three-function copy check fell from 53.35 to 4.97 seconds with identical matches.
* [Local repair retest](docs/LOCAL_EVAL.md#december-15--corrected-insertion-prompts) corrected two malformed examples from the earlier historical trial. Shorter prompts used 35.2% fewer total tokens across both models. Both solved the ledger task but the 9B runner solution was lost. No change to production model selection.

* [Queue ranking](docs/BASELINE.md#december-15--queue-ranking-and-capture) now preserves 186 previously exposed requests. Three matching failures stop scheduled ranking and show an escalation in `sampo next`. The two timers had stopped before the maintenance hold. See [operational checks](GAPS.md#scheduled-work).
* [Bulk intake](docs/BASELINE.md#december-15--queue-ranking-and-capture) can defer scoring to the daily pass. Median capture time fell from 202 to 96 ms with a fake 80 ms CLI delay, deferred ranking and lighter file parsing. Immediate scoring is still the default.

* [CPU intake](docs/LOCAL_EVAL.md#december-15--cpu-intake) raised correct type and size together from 191 to 357 of 858 historical requests with rule fallback. The trial still lost 14 correct decisions. Sampo can now repeat this read-only evaluation. The [model test suite](docs/BASELINE.md#december-15--cpu-intake-and-verification-cost) fell from 136.7 s to 31.7 s elapsed with an extra equivalence check.
* [Queue components](docs/LANE_REVIEW.md#december-15--background-shipping-and-project-observability) now include tracked background shipping, read-only status and concern hold reporting. No production ship, task close or branch deletion was performed.

* [Historical edits](docs/LOCAL_EVAL.md#december-15--historical-edits) yielded one test-pair pass in 24 attempts across four bugs. Only the 9B model with a specific insertion point solved the runner case. The two models used 23,461 tokens including calibration and discarded trials. Routing is unchanged.
* [Lead alerts](docs/BASELINE.md#december-15--historical-model-edits-and-inherited-notes) now distinguish inherited blocking notes from new requests. One of 28 old notes was inherited. Sampo's idle Jeff service is stopped during the hold, releasing about 2.1 GiB of GPU memory. Restore it as recorded in DECISIONS.md.

* [Tool costs](docs/BASELINE.md#december-15--repeated-tool-context-and-command-discovery) attributed 30% of weighted tool exposure to subagent sed and Read results. Sampo now supports [named Python edits](docs/PIPELINE.md#lowering-repeated-tool-output) with validation before writing. Three changes from the retained T-6792 branch passed local checks. The remainder still needs review.

* [Planner context](docs/BASELINE.md#december-15--verifier-clocks-and-planner-visibility) now keeps every recommended file visible across 24 historical prompts at 4,096 tokens. Exact first suggestions improved from nine to 11 of 13 without inference. The tests only measure file choice.
* [Model evaluation](docs/BASELINE.md#december-15--answer-leakage-in-intake-evaluation) now removes explicit work labels. Of 858 held-out requests, 229 carried a recognizable type tag. After the change zero did. Old scores cannot change intake routes. No active route changed.

* [Verifier interruptions](docs/BASELINE.md#december-15--verifier-interruptions) affected 147 recorded stops. Queue age alone no longer justifies a stop. Both watchdogs check worker identity and progress. The number of live stops avoided is unknown.
* [Lead work](docs/BASELINE.md#december-15--shared-landing-history-and-first-stop-costs) fell from 4.488 to 1.071 ms for an active decision with simulated gates. Median first Stop fell from 132.920 to 102.820 ms in fresh fixtures. The urgent hint narrowed from 23 to five eligible starts.
* [Local model trials](docs/LOCAL_EVAL.md#december-15--selecting-listed-files) compared file selection with full planning on 13 reused briefs per model. Constraining output raised exact file sets from 7 to 13 of 26 at 55.4% fewer tokens. 9B proposed more extraneous files. The corrected grader accepted 12 full plan structures and four joint hits in the new trial. The prior 13 and five used a looser grader. Each model solved two of four small programming exercises. Production routing remains unchanged. Frontier parity is unproven.
* [Lead scheduling](docs/BASELINE.md#december-15--lead-decisions-and-batch-ownership) took 28.655 ms at the median versus 73.330 ms on a synthetic queue. Batch selection now excludes 80 assigned tasks. A [read-only preview](docs/BASELINE.md#december-15--circular-waits-and-verification) resolves a 35-unit circular wait in simulation while preserving 22 verification steps. No production batch changed.
* At 68d0c1bbfb the whole run finished 31,259 tests with 27 failing classes. Targeted runs have passing evidence for 22, including all 110 checks in the latest competing run. Stop timing remains variable. Five still require follow-up in [GAPS.md](GAPS.md). All 112 maintenance tests passed. The held inbox has 818 captured tasks, 45 report references and 16 subject matches. Of 72 direct and steering requests, 35 still lack a reference. A reference is a lead for review only.

The original day had **10 verified deliveries**. The short observation before the maintenance hold had zero verified deliveries in 604 seconds. A daily rate, tokens per accepted task and retry rate cannot be calculated for that interval. The complete [before and after table](docs/BASELINE.md#before-and-after) includes p50 and p95, tool errors and stalls. No later live day is available.

* [Transcript and verification measurements](docs/BASELINE.md#december-15--transcript-costs-and-cold-verification) found 2,787,192 excess tokens in the component sum for one maintenance session. The corrected total matches the usage meter. The cold suite budget now accounts for work without prior timings.
* [Prompt and review costs](docs/BASELINE.md#december-15--hook-and-review-costs) fell in isolated replays. Median prompt time fell 11.5% on a repeat run. Three identical design refusals used one strong review instead of three. These are scripted reviews.
* [Lane inspection and recovery](docs/BASELINE.md#december-15--lane-listing-and-recovery) cut task matching time by 97.9% in a synthetic listing. Recovery rejected five stale decisions and preserved three branches previously lost in cleanup races. Acceptance now rejects hidden edits.
* [Interrupted repairs](docs/BASELINE.md#december-15--check-repair-accounting-and-run-history) now resume with the saved task check. Four late changes prevented stale repairs. [Isolated grading](docs/BASELINE.md#december-15--separate-sandboxed-test-runs) keeps uncommitted outputs out of both scores and skips inference if the test sandbox is unavailable.
* [Local model evidence](docs/BASELINE.md#december-15--local-model-evidence-and-status-latency) found zero useful comparisons in 102 shadow records. A fresh child now performs its own guard replay and starts at the unsolved base. In a Git fixture both implementations passed the same reference test. The repeated status read fell from 323 to 6.4 ms. No model quality improvement is inferred from the fixture.
* [Batch proof and contention](docs/BASELINE.md#december-15--batch-proof-and-lock-contention) exposed ten unresolved user requests hidden by automatic joins. The pilot now spends at most three attempts on a busy write. The scheduler recovered both neighbors of a locked lane in the restart fixture.
* [Repeated sweep preparation](docs/BASELINE.md#december-15--repeat-cost-of-a-merged-task-sweep) took 2.977 ms instead of 195.459 ms for six already proven tasks. The sweep releases the landing lock during verification, checks for new edits and preserves later failures.
* [Dependency replay](docs/BASELINE.md#december-15--t-14313-dependency-replay) withheld 64 queue entries awaiting the successors to dropped tasks. The [48-file quick-merge comparison](docs/BASELINE.md#december-15--quick-merge-verification-t-14544) used 41.6% less child CPU. Elapsed time fell 1.2%.
* The earlier deadline cut the be37a812bf run after 13,453 tests. The [resumed selections](docs/BASELINE.md#december-15--results-of-the-resumed-run-and-inbox-review) finished 17,640 tests with 29 failing classes. Four passed on the first rerun, 12 have subsequent focused coverage and three more passed with a distinct test identity. The [next reruns](docs/BASELINE.md#december-15--review-spend-stall-signals-and-isolated-close) covered five more classes. Five still need follow-up. Full release verification remains open.
* [Recovery checks](docs/BASELINE.md#december-15--kept-work-and-recovery-leads) withheld three live workers and three mismatched worktrees from automatic reuse. The inbox now has 49 primary references among 818 captured IDs. Of 72 direct and steering requests, 47 have no match. The count includes earlier test evidence. No task state changed.
* All four December 12 landing stops reproduced with the recorded evidence. Three batch timeouts spent 0.75% of their combined time waiting for slots. The attempt without a base verdict spent 44.1% waiting across the measured stages. The two specific T-13717 regressions passed in the 26-test follow-up. The full run began at 16:27 UTC on 68d0c1bbfb before the replay changes.
* The stall report separates 157 parked or inactive entries from 203 quiet records. The deliberate hold precludes a live stall estimate. Both design review stages now feed their own cost estimates. Worker snapshots agree with the host on all three Git comparisons.
* At fa460820c0, 349 checks in 20 classes passed in 104.9 seconds, plus seven methods in 5.8 seconds with original system file ownership. These cover the failures from all ten classes. The [outbound inventory](docs/BASELINE.md#december-15--outbound-inventory-cost) took 19 s versus 56 s. One simulated SWE failure was stale bytecode. The isolated fix raised that one fixture from 0/1 to 1/1. A full pass on the updated tree is still pending.
* [Inbox item T-11431](docs/BASELINE.md#picker-latency-and-retry-cost--december-15-utc) moved a blocking close off the normal builder selection path. With a simulated 250 ms close the picker median fell from 253.747 to 1.946 ms. The worker uses the existing 30-minute deadline while its monitor is alive. Explicit foreground-only runs remain synchronous. The free retry now leaves missing evidence for the normal land. No production task was closed by this experiment.
* [Postmerge replay](docs/BASELINE.md#postmerge-recording-and-verdict-replay--december-15-utc) found 17 task verdicts for earlier commits. All 17 now wait for their own verification. In an eight-lane fixture, registration fell from 356.783 to 90.638 ms. Under a simulated inherited failure, the strict verifier needed one parent probe instead of 1,304. Both versions kept the entire batch pending.
* [Planner selection](docs/BASELINE.md#planner-selection-at-6d4ffaa7ca--december-15-utc) fell from 847.743 to 11.899 ms for two worker slots. Forming eight-task groups fell from 78.560 to 50.215 ms. The only change to the full worker list was excluding an already-landed task. A two-task landing during a simulated planning request now takes one call, down from three. Production model spending remains unmeasured.
* [Scheduler and landing checks](docs/BASELINE.md#scheduler-and-close-eligibility--december-15-utc) now agree about reverts. The runner withheld four additional landed tasks from duplicate building. Warm history checks fell from 29.872 to 0.958 ms and recovery filtering from 562.810 to 153.605 ms. Cold history reads rose 14.501 ms. The 234 integrated scheduler checks and 58 maintenance tests passed.
* Reference runs now preserve the original answers and their timings. A 40-second fixture formerly appeared as 75 seconds after another session wrote to the same folder. The corrected comparison kept 40 seconds. This result measures the integrity of the scoreboard. Model quality remains an open question.
* The [500-task repeat](docs/PIPELINE.md#two-worker-repeat-on-december-15-utc) passed with two workers, zero stalls, retries or unproved completions, in 638.368 seconds. Scripted workers, disposable Git repositories and no inference. This took 3.6% longer than the earlier two-worker run under different host load.
* Planning now preserves existing acceptance criteria and saved large-task sections. The 16-brief acceptance replay used 89.1% fewer characters. Five large-task planning rounds fell from ten calls to three. The [local route](docs/LOCAL_EVAL.md#direct-local-planning) is optional. There is no evidence yet of production token savings or parity with a frontier model.
* All 24 calibrated pairs passed. The [3,977-test hand-merge check](docs/POSTMERGE_1729.md) had two intermittent failures. Both classes passed in a separate 104-test rerun. A clean full run remains open. The [lane review](docs/LANE_REVIEW.md) preserves conflicting and superseded work for reconciliation.
* The [historical replay](docs/HISTORICAL_REPLAY.md) went from 35 to 70 passes out of 76 in one environment. At 9b72e18d7f, the 71 standard and five ownership-sensitive methods passed in separate runs. Of 41 recoveries, 21 had changed test bodies. A separate 374-check integration selection passed. At 9b72e18d7f, 102 integration checks and 58 maintenance tests passed. The browser job now covers pull requests and the 82 local browser and CI checks passed.
* The native installation check mistook interpreter timing metadata for differing behavior. After correction, 30 matched small-file reads agreed on output and normalized state. Median direct latency was 0.611 ms in Rust versus 25.248 ms in Python. This measures one eligible call. No native installation was changed. The longer Stop window improved from 154.3 to 144.3 ms. Cold starts still varied considerably.
* The [branch review](docs/LANE_REVIEW.md#equivalent-integrations-at-c69ad5bd1d) now accounts for 65 of 653 retained refs including the dashboard work and T-10744. There are 588 outstanding with some overlapping changes. These integrations add no verified deliveries.
* On 3,000 indexed tasks, warm recall setup fell from 13.720 to 0.038 ms at the median. This is one lookup. The most important quality changes were rejecting missing proof, checking overlooked files and preventing stale process IDs from delaying work.
* The next releases are whole-suite verification and backlog settlement, a matched model and cost trial, then sustained real throughput. See [ROADMAP.md](docs/ROADMAP.md) and [GAPS.md](GAPS.md). The rollback table below lists revisions by change.

## Offline queue and branch recovery

At the initial local build ea47928c4a I compared 653 unmerged local refs (641 different commits) in a disposable Git object store. Native Git, with the checkout's custom merge drivers excluded, found the following results. The classification is relative to that commit. Results for two branches considered separately do not establish compatibility together.

|Initial local refs|Clean with a change|No net change|Conflicted|
|---|---:|---:|---:|
|Numbered task or fix|45|16|236|
|Generated worktree|16|14|300|
|Other local|9|0|17|
|Total|70|30|553|

The generated Sampo inbox had 818 distinct IDs, including 614 discoveries, 109 follow-ups, 51 user items and 21 steering items. None of the 818 IDs matched a numbered unmerged branch. Some lane names also disagree with their own commit subjects. Matching a number alone would create false closure. All existing worktrees, original branches, held workers and inbox records remain available. Check live claims, acceptance criteria and proof before reconciling those records. These integrations earn zero production throughput credit so far.

|Local build|Work and evidence|Isolated test selection|Undo on a branch, newest first within the row|
|---|---|---|---|
|13f6ec1a8e|T-14537 removed two invalid helper names from a three-name run. Kept path-based tests, fixed coverage in nested checkouts and checked the number of linked tests. T-13700 exercised replan persistence. T-13699 replaced a growing temp file with a 1 MiB tail and preserved the final wait summary of a 4 MiB stream.|221 passed in 76.7 s|13f6ec1a8e, 6d598b27ae, 8326af730b, 9671caddcd, 84489fc5b1, 1913f8ed74 (merge)|
|427e6d427a|T-14396 repaired repeated-failure signatures and inaccurate file advice. T-14357 preserved edits, stale plans and code review across renames. Reopened tasks retain their binding. T-14549 prevents reuse of an incomplete review and names the reviewed commit. Four of the five reported task files had no recorded adversary review at inspection. Three new pilot tests failed before the patch.|196 passed in 165.0 s|427e6d427a, d8faa38adb, a81091606a, a341425dba (merge), 03737061b2 (merge)|
|955c872464|Reject exit-zero reports with explicit failure or zero-test output. The verifier now proves the prefix of a failed batch at its own commit, yields when preempted, and requires a durable full pass for individual fallback and release credit. Ordinary non-strict projects keep their existing partial verification behavior.|172 passed in 78.2 s|955c872464, 9dea2a4312, e6037de100|
|62e5db75a2|T-6739 / T-4287 reduced a repeat edit check from two modules to one after a pass in the same checkout. T-12863 restored all-or-nothing validation when another task starts during planning. Added T-11893 coverage for test slots. Repaired clock, archive, playbook and inbox fixtures.|228 passed in 109.1 s|62e5db75a2 (merge), 0d1fee7cb6 (merge), 1d40b7ecb0, f7198f563e (merge), f5879a68da (merge), 914df4b72b (merge)|
|371b0a66b8|T-14383 added read-only aliases and corrected nested command hints. T-14040 bounded ledger writes. Under a 1 s hold, the 40 ms test budget expired without changing the ledger. T-13710 distinguished absent IDs from filtered requests. T-13711 changed the launch p90 of [20,21,22,23,180] from 180 to 23. T-10939 proved one relaunch after a wrapper crash. The first wider run caught a missing merge reason, reproduced on the previous build. Both ledger and lane histories now retain it.|158 passed in 75.7 s after correction|371b0a66b8, 8d1595eebb, 7d8639aeb8, 6a82f3f31e, 404fd03751, e3511dd262, 49a3f61575, af68ae61b0 (merge)|
|454fe33f0d|T-12807 added fillable fields to focus and sent six failed requirements back to a planner that previously saw one. Alternating invalid replies fell from 8 calls in 8 rounds to 3. Scope failures fell from 6 calls to 3. One legitimate M-to-S resize used to prevent dispatch. It now launched one worker. Four failures reproduced on 371b0a66b8 led to a sizing fix, an updated retry bound and realistic audit fixtures.|213 passed in 105.7 s|454fe33f0d, 20608880d6, dbfea649ba, f8ea98a622, 6a69a46297, 02b59c0d8c, 1d57aceeeb|
|66caccaa32|T-12812 added rolling one-day and seven-day stage reports and a matching daily digest. One indexed read covers both windows. Old dispatch logs lack the actual model. First-pass credit does not reset when the model changes.|76 passed in 48.1 s|66caccaa32, f844018304|
|b14edb27a5|A missing changelog consumed six drafts in six attempts. The same fixture now makes three, keeps the task open, yields the free close slot and allows a corrected field to progress. A new status flag makes this hold visible.|143 passed in 93.5 s plus 36 script tests|b14edb27a5, 905d313a04, 07c6ab8d89|
|e7577109f2|T-13142 includes T-12301, T-12460, T-13574 and T-13648. One Git tree walk instead of three for repeated comparisons. Reap detached children. Retain the last landing beyond the 3,000-line tail. Release the lock after failed writes. A simulated 60-second wait ran to 61.79 s in an intermediate test. Maximum random delay now stops at the deadline.|218 passed in 82.8 s|e7577109f2 (merge)|
|a9a5ab3df6|Bound report memory, stream cold ledger indexing, reuse decoded offsets and detect same-size corrections. The [300,001-row experiment](docs/BASELINE.md#ledger-report-cost-on-december-15-utc) reduced median cold lookup by 16.6% and peak process memory by 65.3%. Eight sparse queries fell from 116.7 to 0.4 ms after warmup.|162 passed in 66.4 s|a9a5ab3df6, 65b74418b7, 54e5513cec, d2999e3d2a, 777a88b372|
|a28d5ad9fd|T-13713 excludes reverted own commits from laneless closes. On the same historical checkout, 3,237 named candidates became 3,235 with 2,835 explicit merges unchanged. A revert of the revert and an explicit relanding each restore eligibility. Corrected T-13712 close fixtures and two stale landing expectations reproduced at a9a5ab3df6.|129 passed in 140.2 s after correction|a28d5ad9fd, 71b27d09e7, f6b8ade56a, 4e206c857d|
|479ca93839|T-14369 preserves real test failures, isolates failure excerpts and reports per-stage hook timing even on ordinary timed calls. A simulated timer error cannot replace the handler result. A normalized explicitly unmetered URL now works at startup. The live budget and routing settings were left intact.|117 passed in 60.5 s|479ca93839 (merge), ea277bf483|
|699febe0c4|Commitments skip unrelated tasks and require an attributed personal prompt. The large synthetic queue showed 26.7% lower median prompt latency, 14.2% lower startup latency and 4.0% higher Stop latency. See the [workload and limitations](docs/BASELINE.md#planning-and-hook-workload-on-december-15-utc).|113 passed in 65.5 s|699febe0c4, a81d11227b, 319a737129, 3f20df1975|
|b84e807e67|T-14397 handles cache-only dependencies, respects pending edits even with untracked files hidden in Git and expires stale clean readings. The periodic feature check skips duplicate archive reads. Median cold next-task time fell 12.9% in three paired trials.|145 passed in 70.5 s|b84e807e67, 7af459a627 (merge), ab55b3e061|
|085c139b81|T-12814 adds checked paths and small symbol hints to the planning prompt. A replay of 51 user requests found tracked checks for 25 and possible code to reuse for 17. Suggestions give no completion credit.|148 passed in 78.6 s|085c139b81|
|cd71aa3cb1|T-12810 links a promise to the one open task in its paragraph. A two-line reply that had blocked now records both commitments against the task with no duplicate inbox entry. Ambiguous and unrelated references remain unbound.|225 passed in 145.8 s|cd71aa3cb1|
|b003343d58|T-13182 adds a report-only overload line to serial and parallel runs. A nine-tick simulation produced two lines for two episodes across missing readings. No new sampler or automatic priority change. A week of live observations is still needed.|109 passed in 79.4 s|b003343d58|
|a40a181550|Restored the missing JSON import for builder cost reports and updated fixtures for file evidence, actual task size and an independent base verdict. Two benchmark fixtures had attempted to close before committing the change. They now run the check on the committed repair.|212 passed in 180.1 s|a40a181550, eaae30eca5, a934102b8d, d6546a6cb7, f0f54a0a39|
|9d9282cf8c|The runner now counts two failing methods in one split class as one failing class. Both exact identifiers remain available for retries. The record keeps the job count and adds classes_failed.|101 passed in 84.0 s|9d9282cf8c|
|34eb9f4abf|T-12817 returns repeated labeled defects to the lead. In the high-severity fixture, paid fix attempts fell from two to one and reviews from three to two. The medium-severity repeat stayed open. The first implementation was reverted for referring to prior evidence on the first pass.|112 passed in 76.8 s after correction|34eb9f4abf. Leave the earlier revert pair in place|
|7058c23c39|T-12826 requires a registered plan for the local repair comparison. [The preview](docs/LOCAL_EVAL.md#register-a-new-local-comparison) cost zero calls. Simulated stops occurred after one call for truncation or token excess, five for a broken control, six for the pilot bar, against ten for a completed comparison. No inference was started.|42 script checks passed in 1.24 s|7058c23c39|
|b76cd9b8c0|T-14457 bounded keeper waits to 360 seconds for a five-minute cache and 3,660 seconds for a one-hour cache. A 90% reading bypasses the wait. Trigger and hook reports now expose inactive rules and estimated injected tokens.|186 passed in 82.7 s|b76cd9b8c0 (merge)|
|7a6dc79a8c|An explicit keeper session obeys dry mode and must match the checkout. Simulated panes received zero writes during dry runs and across checkout boundaries.|100 passed in 54.7 s|7a6dc79a8c, d14ea45e97|
|95a0756f4b|Restored express dispatch, equivalent evidence and close reuse fixture coverage. The close count fixture controls its linked checks independently of comment mutation.|137 passed in 63.4 s|95a0756f4b, ecf8d42408, 02a9fceed0|
|c2ad8da1be|Exclude unrelated landed files from automatic hunk proof and note refusals. Test extensionless commands, stop on binary changes or unreadable patches, and pin the file list and content to one snapshot.|170 passed in 86.3 s|c2ad8da1be, ab88f66672, 902087bdbb|
|501447a6f6|Share one tree for the file preflight. Eight snapshots became one and the seven-sample median fell 78.5%. A subsequent run sees fresh edits.|339 passed in 173.7 s|501447a6f6|
|ed7df53362|T-14533 ranks eligible cards by the current task, records call status and error category without inputs and checks old export bytes before replacement. An interrupted manifest write preserved the prior version. The first merge failed three checks and was reverted before integration.|502 passed in 88.2 s|ed7df53362. The earlier merge 1bf49d2fcf and revert 7cb6378b43 cancel each other.|
|871d29bc36|T-14534 shows expected versus observed facts and concise errors to the card writer, separates direct calls from unused offers and requires explicit write targets. The trial branch changed a file with no path supplied. The revised version reports bad input.|749 passed in 129.0 s|871d29bc36 (merge)|
|73d4193b01|T-12827 added the [stale lane review](docs/LANE_REVIEW.md). The 204 bound tasks include 12 clean candidates, 39 conflicted changes and one matching tree. Later edits on 66 landed lanes require a fresh acceptance check.|49 script tests passed in 1.47 s|73d4193b01|
|badc332b94|T-13653 removed repeat close nudges while a land or its post-merge wait is active. Three repeated stops produced zero new demands. A new demand appears after the hold ends.|97 passed in 58.3 s|badc332b94 (merge)|
|add4ab71d4|Repaired the keeper and card map entries after MapShards and MapNearCopies failed in a wider run. Restored the previous working entries first, then updated them in place.|9 passed before and after the rewrite|add4ab71d4. Keep 90080d4f07 for the prior working text.|
|4fd05decaa|Stop no longer asks a focused builder to switch tasks. Independent lanes can still get work.|255 scheduling and docs checks passed in 87.6 s|4fd05decaa|
|3373839b31|T-12824 moved pure parsing out of project setup. The 17-case median fell from 12.938 to 0.008 s, before consolidating a duplicate.|141 passed in 87.5 s|3373839b31, bcda599812|
|9784fcfa85|Added a read-only test cost audit and moved 46 redaction cases to a plain test class. Their runtime fell from 23.392 to 0.095 s.|53 script checks in 1.508 s and 141 wider checks in 58.6 s|9784fcfa85, 42f06905bb|
|095fe29a8f|Shared pipeline scheduling paths, corrected restart and verification fixtures, and rechecked pending writes once during audit. The 21-task train that left one task active closed all 21. Separate tests block genuine drift.|154 passed in 143.7 s|095fe29a8f, 3976f7b549, 379ab2f962, d2ddd6c37a, 26f3a10a06|
|1f96ad6b7e|Smith rejected missing coverage before creating a task, kept the medium tier, stopped selecting tools before a title existed and supplied task type during ordinary review. Updated one-way and waiver cases to reach their intended gates.|9 focused checks in 5.945 s. The first wider run reproduced one pre-existing card miss, resolved below.|1f96ad6b7e, 5d83bb2c22, e660bedc92, 089fce9ad3, 4939f1433b, aac71aebcc|
|3b6c1be271|[Test audit](docs/TEST_AUDIT.md) ranks measured groups first. Removed six further equivalent selectors after inspecting their fixtures. Seven-class wall time fell from 18.987 s to 18.245 s in one pair.|70 passed after consolidation and 54 script checks passed in 1.483 s|3b6c1be271, 02ffe828d6|
|d432204b20|Two revised card descriptions cleared the existing retrieval cutoff. Hits in the first three rose from 170 to 172 on 217 probes. The previous test_smith_cards.Cards miss now passes.|685 checks passed in 270.6 s, including the planner, card and duplicate-check selections|d432204b20|
|4c525c8c29|Eliminated nine unused worktrees in the repeat detector tests while retaining all wait and escalation cases.|9 passed in 1.648 s, previously 3.123 s|4c525c8c29|
|39177cd6bb|Applied the existing platform requirement to 20 execution cases. The Linux host still runs them. The simulated unsupported platform keeps static cases and checks refusal.|25 passed in 11.281 s|39177cd6bb|
|93443fc196|Ported T-14265 source without session captures. A warm poll over a simulated slow scan fell from 7.7773 s to 0.0139 s. Tests include expired entries, checkout mismatch, a fully uncached read and early refresh completion.|272 pane checks in 15.70 s, 28 cache checks in 30.27 s and 12 focused checks after invalidation|93443fc196, 528a3be738, a530b7622e. Keep the old working map entry as described below.|
|76ee396ee4|The previous pane tried a failed status command 46 times in two minutes. It now tries three times, shows a pause and allows a manual refresh.|273 pane checks in 16.12 s plus an independent simulation with a two-minute clock|76ee396ee4|
|59aab4d306|Repaired the dashboard map entry after the read-budget checks rejected its initial length.|9 checks in 0.101 s|59aab4d306 for the last good text. Revert a9c08517fc only together with 528a3be738 when rolling the whole change back.|
|1d71192a84|Smith can carry one explicitly declared new output per follow-up gap through planning. Five invalid candidates no longer prevent a valid sixth from reaching verification. Corrected commit, restart, lock and dirty-lane fixtures. The preceding dashboard integration passed the 195-check rerun in 65 s.|Seven failures across six classes in 36 tests before. 86 passed in 87.6 s including all seven classes. 105 planner checks in 146.6 s and 54 script checks also passed.|1d71192a84, e46a5095ea, 5144cdcd40, c780ee6b42, f8c4be9b98|
|b7283b150d|T-13474 merged with load-aware restart waits and assertions on both reply budgets. Local editing now accounts for prior writes, the offered tools and turn instructions. A repeated listing during prompt trimming fell from 6 reads to 1. Closed test fixture files.|246 passed in 115.2 s through 08c9461455. After selection of actual tools, 94 passed in 49.968 s. 19 checks in 10.510 s without the file warnings.|b7283b150d, 7b42e0ddf0, 08c9461455, 5b27b822eb, 35b052e664, 1381ec9149 (merge)|
|24d828a18b|T-14233 now reports refusal or a busy budget write and preserves an earlier successful update. A multi-trigger budget changes all rows together. Malformed tables survive a write attempt. T-8907 clarified GitLab and Bitbucket support. T-3801 already refuses a second answer in second.resolve_dissent.|158 passed in 90.7 s, 15 simulated forge checks in 17.425 s. T-3801's regression check passed as part of the 380 checks at e17c0cbc0c (131.6 s).|24d828a18b (merge), 62d7878045, 8d0e4803fb, dd270c1420|
|f67e694f2f|T-14205 optional renderer stops on three lost pane readings and leaves a static backlog still. Four simulated seconds fell from 20 frames to 1 for idle, CPU 0.962 to 0.067 s. Registered six capabilities. Corrected file scope inference, CLI help and shared instructions. Reduced the combined fixer and resolver prompts from 8,822 to 5,402 bytes.|353 passed in 64.4 s after two failed integration checks and a stale fixture set were corrected. See DECISIONS.md. Real display acceptance remains open.|Revert f67e694f2f, c39438e65a, e35a6b4f38, 410b46d8ad, 1573e301f4, 34d2c6209e. For the renderer revert e5ddb81fc2, f8b8625f7d, f20870b8c8, ceb221e6d8 and 724c25cf1b together on the rollback branch. Leave the paired reverts intact.|
|f974120299|Stopped a failed join from dropping the last task owning a failure. Rechecked both tasks at mutation. A scan of 1,200 temporary brief files fell from 25 reads of the task list to one, median 144.65 to 6.13 ms.|45 passed in 9.672 s. The historical 157-class replay earlier at 1381ec9149 still had 101 failing classes in 1,543 tests. These focused reruns do not certify the whole suite.|716beb5127 then 5e6f978630. Leave f974120299 and its revert paired.|
|5a8ce428b3|Shared the duplicate scan with next and recorded its role in the review inventory. Six far-future scheduling tests now reach the intended checks. Genesis resolves state and status to their real module. Updated the fast-merge probe inventory and CLI reference.|475 passed in 104.8 s through e149ce91bc. 17 extra checks passed in 4.58 s.|5a8ce428b3, 63014d2a10, e149ce91bc, 716beb5127 and 74e659b5f9. Apply 716beb5127 only once.|
|f2f7ecf384|Fixed false map and legacy import warnings on public modules. Added cross-checks for the linked entries and the imported merge test. 318 map warnings reduced to zero after five documentation repairs.|96 repository and rules checks, including the two-lane merge canary|f2f7ecf384, 2e50293414, d2d8945b45, 32adc59e0f|
|0af0838dfc|Separated candidate failures from trunk results in the restart test. Asserted the escalation outcome when the state lock stays busy.|112 acceptance, restart and baseline checks plus 54 maintenance tests|0af0838dfc, 8465bf7edc|
|2b15ea012a|A planned worker lane ran its real failing check, made one verified fixture commit and stayed open for review. Missing models now exit 1. Codex 0.177.4 rejected the old flag and accepted the new scoped launch and resume help probes.|244 worker, session, recovery and repository checks|2b15ea012a, 7e5c6bbb8f, db4183e81d, c9f6bdba8f, a59a3f59e9|
|386192bf9f|T-10613 now supports named Smith builders and independent tool-free Codex audits of complete changes. A truncated stream or reported gap yields no audit. No live backend acceptance yet.|294 checks including all audit and idea tests. 33 documentation and registry checks|386192bf9f, d3bf65414d, d215bfa607, c9f14ec700|
|a31cedecc1|Saved work comparisons identified 12 snapshots under 10 task IDs, including 6 with merged tips. See docs/LANE_REVIEW.md.|56 maintenance tests including a merged test with an unmerged implementation|a31cedecc1|
|c406222268|T-12471 queues a manual merge through one bounded lock wait. Recheck pause, test command and permission at acquisition. Automatic wait unchanged.|147 checks passed in 85.7 s|c406222268 then 5914eb3db5|
|5d2f27b032|T-11056 defers imports and shares the train ownership check. In eleven warm samples the median Stop CPU time fell 19.9% and MessageDisplay fell 9.3%.|43 initial checks, followed by the scheduling run below|5d2f27b032 then 3be3ee58e8|
|e4973787f8|T-13818 keeps the lead off runner-owned work. Protect builder focus while allowing an independent plan or lane and a single renewed reminder.|Two reversions are recorded in DECISIONS.md. 448 wider checks passed in 219.2 s.|e4973787f8 then 895f5287a2 returns to the pre-4fd05decaa scheduling behavior. Leave the paired reverts intact.|
|8cb1c072c2|T-9056 checks failing method identity, completeness and message. Persist one proof snapshot and evict by write order. Four false exemptions reproduced and removed.|51 proof checks, 53 on cache refresh, 23 on eviction and 19 on truncation|8cb1c072c2, 09dc7fab2e, 86ce0175bf, 90946f3f99|
|58f699ee66|T-12529 reuses surface settings for the duration of one check. Two samples fell from 7 to 2 and 8 to 1 reads.|34 checks passed in 21.4 s|58f699ee66. Undo the operator notes with a9485e6a93.|
|bf1dc3d1d1|Intake includes discovery in the deadline, honors a named benchmark winner and preserves the stricter confidence floor. A newer held-out result can replace an older one. A superseded approval cannot reactivate its demoted model.|225 routing and integration tests passed in 131.2 s. The earlier merge and proof follow-up passed 219 in 84.8 s.|bf1dc3d1d1, 2a4f5c1b35, 2dd2d5f213 and 7dd15fdedd|
|8f49299e82|Smith's whole-request fixture now declares the file its follow-up must create. Verify content and all four closes.|12 cases passed in 77.5 s|8f49299e82|
|aff12ba349|T-13538, intake portion. Account for all 1,577 captures. Keep 749 batch members and ten lane assignments out of the 818-item main inbox. Preserve five conflicting pairs, resume interrupted joins, reject stale replies and decide each task independently. Full replay of 403 eligible tasks reduced projected requests from 313 to 101 and prompt characters by 50.0%. No live decisions.|251 intake, backlog and shared checks in 96.6 s, 56 maintenance tests. See [replay details](docs/BASELINE.md#inbox-accounting-and-triage-replay--december-15-utc).|aff12ba349, 419e23b775, 3e68f48cd4, e6d676ec71, f89285410c, e428a61926, 5e88ba55b0, 02ec28417a, acd413b0d2, 79be06e916, ccd41f6a3f|
|aed10dcea7|T-12169 adds local matching-line search for retained failures. T-10932 records explicit Claude action-check failures. Keep a model's proposed prior work open until it is verified, reject ambiguous replies and report only successful changes.|181 runner, sweep and shared checks in 88.8 s. Separate CLI selection of 65. Search over 100,000 synthetic lines returned one hit.|aed10dcea7, 96e63fb009, 56c543d018, 2d71c8202c|
|8b45b28827|Planner selection no longer offers members of an open batch. It admits direct steering requests. Preserve relevant added instructions and return parseable JSON for large briefs. Distinguish IDs, paths and tags when new captures exceed the inflow budget.|221 planner, slot and shared checks in 91.1 s at 4619474e39, then 35 inflow, prediction and duplicate checks. Previously failing test_ahead.Act now passes unchanged.|8b45b28827, 4619474e39, 5d642aaa74, dcaa5d5db1, 3d21391ba1|
|9ca9e4dce2|A stronger check can be adopted after proving it fails on the starting commit and passes on the same worktree recorded in the proof. Corrected train, recovery and selector tests to exercise current policies.|202 lane, train and shared checks in 118.9 s, then 172 proof, selector and shared checks in 65.8 s. 56 maintenance checks also passed.|9ca9e4dce2, ab1f93804a, ae317f2a15, af7e5e8467, 5224517698, 1d213be10b, d8a30700ed, 30f549a5c2|
|642b21fb87|Restored evaluation homes renew their marker. Smith's scripted check covers the file it declares. The offline recovery drill distinguishes model probes from the actual launcher and waits for a successful brief before focus.|The five previously failing classes passed in a 119-test selection in 97.6 s. The simulated builder drill covers five stop causes. No live model was scored.|642b21fb87, 1d98d2a2ce, af1ef29305|
|8d8ddc1e2a|Merged the bounded background-test wait, common catalog fixture, offline expert planning and paired model comparison. [Usage](docs/bigmodel.md). Capped routing data, keyed comparisons by scenario, bounded child processes and checked output paths before execution.|177 tests in 80.2 s, plus 56 maintenance tests. Synthetic expert planning took 42.5 ms vs 143.9 ms of CPU. No inference gain claimed.|8d8ddc1e2a, acab96dc89, 9a3cb080d9, 84a89b8485 (merge), 1cc8cb405e, 6d049a9fa4, 4860fad32e (merge), 966f4f8880 (merge), 31ef2bc81a (merge)|
|ff45a7c9c7|One daily call and time budget for user review and automated discoveries. Stop scheduled or manual triage after three consecutive failures of the same kind. Reject ambiguous replies and leave unrecognized sweep decisions eligible.|169 backlog, planning and shared checks in 70.9 s. 56 maintenance checks. Simulated provider outage on 10,938 inputs fell from 141 calls to 3. No live tasks changed.|ff45a7c9c7, 98630a4542, 98cd46329d, 6129f868c2, 13f37e08bf|
|41f168a08b|Review lock contention and restarts now preserve one charge per saved round. A torn file started five stub reviewers before the fix and zero after. A failed fallback write now names unsaved events.|118 review and integration checks, 56 maintenance|41f168a08b, 2ef45c37d6, 8b0e70a372, 4f3cdc6380, bb2ab32f3c. Drain pending records with the fixed version first.|
|66e4806148|An isolated 16-item generation sample went from one named and one paid-provider stub call to two named and zero paid calls. Failed workers now report their GPU wait. Incomplete samples stop before judging.|118 model and integration checks, 56 maintenance|66e4806148, 00df91f0ae, 44959f4935|
|a9eb322f15|T-5881 active brief cache documentation. The fast path still expires at ten seconds.|33 map and documentation checks|git revert -m 1 a9eb322f15 after undoing the freshness clarification|
|fa88c4155f|Status cache key p50 fell 4.313 to 1.088 ms. Removing disk flushes from disposable test briefs reduced one 11-test run from 41.07 to 1.97 seconds. Atomic replacement and production durability are unchanged.|131 report, storage and integration checks|fa88c4155f, a644a82bc9|
|68c3a7d71d|T-14516 partial. Filter failed or unverified examples before training. Distinguish claims, hidden passes and verified closures. Reuse the grade, skip unused findings inference and count changes by named cards. No new model win claimed.|465 card, journal and integration tests, 20 exam checks, 56 maintenance|68c3a7d71d, ee98ac55ef, 7bd9a20dc6, cd418572b4, 7681c39482|
|95cd8629ed|T-14522 partial. Session start map passed. Exercise trusted and relocated test state explicitly. Rolled back and restored the promotion changes with the decision inventory corrected.|30 rollback, 41 restoration, 11 startup and approval checks, then 456 core, routing and integration checks|Revert 95cd8629ed, then 567c2f936c to restore the earlier inventory. Revert 6547e95905 to restore the prior tier fixture.|
|d8c7d92f75, 3335659d93, 6a055ff84a, bb0956d1a0, ddb2959112|Planner updates are atomic under the task lock. Protect evidence indices, deduplicate exact copies, narrow response templates and escalate failed calls. Six attempts against invalid replacements produced three calls and one escalation. Twelve timeout opportunities produced three calls. On 16 briefs with repetition, two simulated fills used 82.8% and 76.1% fewer prompt characters.|127 then 130 planner and integration checks passed, overlapping selections|ddb2959112, bb0956d1a0, 6a055ff84a, 3335659d93, d8c7d92f75|
|d8bb4c505e|Read-only acceptance and branch census identified 1,223 repeated requirements and 126 open tasks with attributed, reachable tips. No task credit.|58 maintenance checks and live read-only comparison|d8bb4c505e|
|287fd154ff, ca64185c56|Preserve scoped neighbors on timeouts and exclude unanswered IDs from progress. Mixed batch and individual scope retries across simulated restarts dropped from nine calls to four for two briefs. One escalation per brief.|Three and six targeted tests, then 164 checks passed in 76.6 s|ca64185c56, 287fd154ff|
|f648affcf1|T-10144 refreshed the Sampo command index and counts. Ten missing commands, three duplicate entries and four misplaced commands corrected. All 12 diagrams rendered in each of four views.|12 showcase checks passed in 2.783 s with pinned Mermaid supplied locally, plus 12 screenshots|f648affcf1|
|91830ea4a4, 6ff70212da, 07ca665e78, 2ad697382b|[T-14545 investigation](docs/POSTMERGE_1729.md). Restore lock reporting, avoid re-launching legacy suites, align cleanup and disk accounting, and fail closed on unproved merge trials.|14, 13, 42 and 16 targeted tests passed|2ad697382b, 07ca665e78, 6ff70212da, 91830ea4a4|
|a5d9fd935a|Retain existing acceptance checks, reject missing requirements and omit completed entries from the reply template. On the same 16 briefs the acceptance simulation now uses 89.1% fewer input characters.|74 PlanHeads tests passed in 37.1 s|a5d9fd935a|
|5ab5f2e9ba, ee0be9449f, 3cc866beff|T-14523. Read across ledger rotation, record every returned card in bounded groups and use the resolved name. The retained history contains 740 reads and 3,044 injections.|329 library, authoring, mining and planner checks passed in 101.1 s. Read-only comparison matched a second implementation.|3cc866beff, ee0be9449f, 5ab5f2e9ba|
|b9ecb71626, 0c9803d2d5, db779bf868, db9a255eb5, 3d5255fe0f|T-14494 partial integration from T-14531. [Local planning](docs/LOCAL_EVAL.md#direct-local-planning) is opt-in. Ranked files now fit 50 of 50 sampled scope prompts, up from zero at 4,096 tokens. No live routing change.|267 scheduler and model checks, 10 budget checks and 12 focused checks passed with overlapping coverage|Remove both planning role overrides or revert 3d5255fe0f, db9a255eb5, db779bf868, 0c9803d2d5, b9ecb71626|
|6f0bcada6a, b5b0cd36ec, d1319ad207|An explicit working-set role consults one local profile, with static selection on failure. One inference request per planner attempt. Contention backs off without using an attempt.|44 explorer, 62 transport, 19 contention, then 351 combined tests passed. Selections overlap.|Remove the working-set or planning keys. For code revert d1319ad207, b5b0cd36ec and 6f0bcada6a before reverting the planner series.|
|5aceebd1b6|Calibrated five more historical repairs with adjacent behavior held constant. All 24 pairs passed on their recorded revisions.|24 intended reds, 24 adjacent passes, 48 fixed passes. All 48 passed together at fae4046784 in 39.710 s.|5aceebd1b6|
|b3af40e8f1, 1bb7cae091|Serialize the close marker with newer task changes. Test the order of dependency merges and require both close commits.|11 lock checks, 12 dependency and audit checks, then 104 tests in 111.5 s after [two failures](docs/POSTMERGE_1729.md).|1bb7cae091, b3af40e8f1|
|fae4046784|Large plans now pass validation before saving. Preserve saved sections, discard stale replies and stop at three refusals. Five simulated restarts took three calls instead of ten.|31 planning and section checks in 27.409 s. Broader 280-test rerun passed in 142.2 s.|fae4046784|
|cca2900600|Restore the 1.5× file relevance weight when a worker starts outside the project. Find the active brief through the existing index. Warm median for this step fell from 13.720 to 0.038 ms on 3,000 tasks.|22 recall checks, then 125 broader checks at 5a69794915|cca2900600|
|5a69794915, c14e155685|Check both lane memory policies and account for ten missing prompt sites, including the CLI fallback.|13 memory checks, 17 prompt inventory checks|c14e155685, 5a69794915|
|fb0ed80825|Require the earliest linked done task's recorded start. A failed launch, signal, timeout or previous negative cache entry cannot establish the before-test.|14 goal checks in 13.140 s|fb0ed80825|
|53fdf9f8b8|The 80-operation crash test forwards all write options, requires a simulated interruption and lets programming errors surface.|2 lifecycle and state view checks in 5.065 s|53fdf9f8b8|
|98e86915bc|Count unflagged summaries once per turn before machine text is filtered. The fourth request now sees two compactions in the fixture.|62 meter checks in 9.529 s|98e86915bc|
|be9eaf9bb3, 61a4b7adb5|Test the cost warning and next queued task. Give slow-task lists and details the same fields. Only details read process profiles.|3 pace and 26 slow-task and profile checks|61a4b7adb5, be9eaf9bb3|
|df759de2ae|Use separate test measurements for worktree directory allocation and regular files charged to the cache cap. No cleanup behavior changed.|216 disk checks in 39.231 s|df759de2ae|
|6a0527a1bf|Use process start times to reject stale task finish markers before delaying dispatch or suppressing edit evidence.|62 hook and drive checks in 51.351 s|6a0527a1bf|
|581b6abab9|Check the close owner's start time before sharing a trunk turn. The board reads the same marker. A reused pid cannot bypass the held train lock.|22 checks in 52.952 s including a changing trunk|581b6abab9|
|bef7dfcabf|The merge queue and ETA read the same owner. Only a held lock counts toward elapsed time. Clear the owner before releasing the lock.|41 ETA, handoff and liveness checks in 16.511 s|bef7dfcabf|
|a0c0cb8ddd|Check that preflight previews a landing without recording one. Exercise both title-derived and unavailable changelog lines.|20 preflight and landing checks in 21.391 s|a0c0cb8ddd|
|d688564b80|The dashboard URL command emits only the configured Factory address. It exits unsuccessfully with empty stdout when there is no hub.|8 watch and URL checks in 5.233 s|d688564b80|
|7189844cb2|Successful medium-task close fixtures now use actual linked checks. Removing one of the two changes must fail the second fixture.|2 targeted cases, then 24 tests in 30.3 s|7189844cb2|
|315d419b13, d985991c9a|Compare all preexisting entries in a migration dry run. Name the file the critique fixture intends to create.|11 tests in 4.370 s|d985991c9a, 315d419b13|
|7d09c8db90|Separate the comparison judges' verdict keys in the disposable Louhi experiment. Preserve the shared measurement cache.|5 tests in 125.897 s, including all three failed growth cases|7d09c8db90|
|49e6015c92|Use the same path filter for deciding whether to run proof and selecting what to test. The mixed case now catches both an untested Dockerfile and an untested TOML change.|8 focused checks in 6.087 s|49e6015c92|
|869d2109e8|Mark failed launches and empty suites inconclusive when checking an original goal, a criterion or a code change with one hunk removed.|Five negative cases reproduced, then 42 checks in 42.619 s and 2 real-change cases in 4.994 s|869d2109e8|
|39419dd75b|An added regression test cannot turn an interrupted or empty repair attempt into a proven fix. Inconclusive rows never pair with later passes. Preserve the explicit hang-repair protocol.|Three false proofs before the change. 17 checks passed, then 41 in 43.657 s.|39419dd75b|
|cfdee889d0|Revert an empty file or a mode-only change in scratch when no text hunk exists. A failed restoration counts all remaining checks as unrun.|6 targeted passes and 2 checks of the restore and whole-file paths|cfdee889d0|
|4a39121760|An idle Stop check no longer imports the lane runner or writes a lock. Nine-run p95 fell from 154.3 ms to 143.3 and 144.3 ms.|17 train and wait checks, the speed gate and a 129-check wider run|4a39121760|
|77dc55b99b|Check the actual warning rule hit before testing retirement advice.|4 cleanup tests|77dc55b99b|
|c5ac6ed70c|Exercise invalid mentions in both the manual and a map shard. The old fixture now names a real command.|3 documentation scope and drift checks|c5ac6ed70c|
|ca268c731e|Name 14 missing task and performance verbs on the site, clarify the account display and require the Works gallery.|14 CLI, site and link checks|ca268c731e|
|5ad7ed8cea|Run all three browser suites on pull requests. A failed browser job now fails the workflow.|82 CI and browser tests with Chrome required, 123.7 seconds. No hosted run.|5ad7ed8cea|
|e0c5b241f8|Distinguish read-only mount flags from free disk readings. Still catch capacity reads on the same line.|7 disk checks|e0c5b241f8|
|84869ac474|Distinguish explicit human preferences from autonomous design choices in the directions skill.|5 ledger, skill and size checks|84869ac474|
|d93a3309ed|Test the checkout's own CLI in a private initialized project and scan this repository for standing instructions.|21 standing checks|d93a3309ed|
|41cc9811d8|Require the self pass followed by all five review sections, with the existing size and content checks.|13 large brief checks|41cc9811d8|
|9b72e18d7f|Exclude only validated Python phase clocks when checking native hook equivalence. In a direct small-file read the native p50 was 0.611 ms against Python's 25.248 ms.|11 checks including an offline Rust build, state and exit differences and invalid phase controls. Separate 30-pair benchmark.|9b72e18d7f|
|84f611881b|Share revert-aware history across the runner and landing sweep. Remove a stale retry candidate.|27 checks, including a revert of a revert and incomplete history|84f611881b|
|0e6ea8aa85|Preserve a reverted task and checkout during close and cleanup.|16 focused checks, then 160 in combination|0e6ea8aa85|
|cea7f89928|Check the landing and both retained branch names under lock before a background close.|18 checks including a stale selection, later work and three Git errors|cea7f89928|
|66fdc09711|Route explicit hand merges and batched work to the landing sweep without broadening background closes.|20 checks, four more candidates protected from a duplicate builder|66fdc09711|
|58dfd4ec7d|Skip absent recovery folders. Read merged tips in bulk and check unresolved branches individually.|23 checks, then 234 across the five changes. Six paired scans preserved order.|58dfd4ec7d|
|5c25d1cf41|T-12516 reports the prefetch switch that actually stopped work. Keep one changelog entry.|43 prefetch, alias and plugin checks|revert -m 1 5c25d1cf41|
|48bd4d9f57|T-9204 assigned branch, synchronization only. Both parents already reachable.|9 scheduling checks and identical tree|No file change. Compare 6b4f7f5343 against the first parent.|
|82f35f28e8|Store reference times with the grade. Suppress mismatched or unidentifiable legacy timings.|Three failures reproduced, then 33 checks passed.|82f35f28e8 after 7e1e476577|
|7e1e476577|T-3971 reference sessions get isolated scratch space. Lock regrading and model changes.|Five failures reproduced, 49 focused checks and 129 combined checks passed.|revert -m 1 7e1e476577|
|403a52c08c|Withhold quiet search when saved output cannot be redacted.|30 checks including recovery after list repair.|403a52c08c|
|ddb1229a97|T-8904 preserves user preference across truncation and reads each digest once.|66 passes, one skipped in isolation. Real configured-term scan passed separately.|revert -m 1 ddb1229a97|
|c19d8a46ee|T-9204 default and descendant planning branches superseded by the integrated worker.|55 checks including worker slot and budget limits.|No file change. Review 7f3409289a against the first parent.|
|7a9367ec6d|T-6673 preserves the single entry written at close.|Two flake cases and changelog checks in a 24-test selection.|No file change. Review 2f32990087 against the first parent.|
|ffa03924d1|T-6640 preserves the shipped live console over the earlier draft.|Same 24 checks including two Chromium cases.|No file change. Review 81e6558c0e against the first parent.|
|2e8f900b0d|Plan only available slots. Keep urgent dependency priority without ordering the entire queue.|112 checks and six paired choices|2e8f900b0d after 6d4ffaa7ca|
|6d4ffaa7ca|Share landing decisions with the planner. Discard replies overtaken by a landing before the next call or write.|181 runner and planning tests, 58 maintenance checks. One simulated race fell from three calls to one.|6d4ffaa7ca|
|0c2cb4ab5b|Write the quick-merge marker with the pending record. Eight lanes now cause zero queue scans and eight record writes.|20 quick-merge tests. Paired recording median fell from 356.783 to 90.638 ms.|0c2cb4ab5b|
|cf7ec0408f|Bind the live behavior lock to the latest landing, the individual merge, its record and any required whole-suite proof.|93 distinct closer checks including a real Git batch. All 17 stale verdicts now wait.|cf7ec0408f after 500763d94a and 71dec0f42b|
|71dec0f42b|Require a successful integer exit for each command. Ignore incomplete evidence and refuse to skip a full path check after skipped tests.|142 checks, including cache, path and closer regressions.|71dec0f42b|
|469ba14a7d|Diagnose the oldest reconstructed merge before attempting a full proof of the rest. Preserve ordinary batch rules.|44 postmerge tests. Parent probes in the simulated persistent-failure case fell from 1,304 to one.|469ba14a7d|
|500763d94a|Bind a criteria waiver to a successful direct landing. A live suite still has to judge it.|98 builder, closer and release checks.|500763d94a|
|b79ec8bccd through e364681f87|Reconcile 17 equivalent tips after checking the tree against each new parent.|58 before and 146 after. All 17 trees unchanged.|See the [per-merge table](docs/LANE_REVIEW.md#equivalent-integrations-at-e364681f87). No files to roll back.|
|ba65b6b5d0|Keep the free retry free of paid close-field drafting. Leave an unanswered field open and reserve a separate budget for the normal land.|42 checks and 19 after the evidence-key adjustment.|ba65b6b5d0 after the worker changes|
|f1e5bbb75b|T-11431 moves normal runner retries into one monitored child per project. A full sweep takes priority. Stop the worker session after 30 minutes.|131 checks including a real child timeout and a fresh interpreter. The isolated picker stayed available.|f1e5bbb75b after 93dc3c9d90|
|93dc3c9d90|Hold one task after three identical worker exits. Release on changed evidence and reset the streak after a normal return or different exit.|47 focused checks, then 149 including audit holds, drafts and startup.|93dc3c9d90|
|036651b244|Report retry worker interruptions, timeouts and holds. Keep historical stalls distinct from remaining blocks.|59 maintenance checks. The original day's counts were unchanged.|036651b244|
|121e0ca587|Check the detached commit, working files and index before and after each preliminary check.|Three kinds of writes and a read-then-undo sequence lost false credit. Six checks passed.|121e0ca587|
|e6fff2fa7c|T-14294 skips duplicate or already proven commands before opening scratch worktrees. Finish judges every command independently.|25 tests. Ten repeated batches of six proven tasks took a median 2.977 ms, down from 195.459 ms.|e6fff2fa7c|
|69e189bad7|Discard preliminary results after a concurrent brief or environment change.|11 tests including an intervening failure.|69e189bad7|
|203ae589c9|Exclude a full check that observed changing files from both reuse paths and positive step evidence.|51 tests including returning to the original tree.|203ae589c9|
|c0b962ab41|Run the shared gate outside the land lock. Refresh holds and candidates before making changes.|Eight tests including a pause and an edit during the gate.|c0b962ab41|
|dab14c23bf|One worker claims each task until finish and commit return. The kernel releases interrupted claims.|13 tests including duplicate submissions and recovery.|dab14c23bf|
|454552af09|T-14294 moves the sweep's checks and closes off the land lock. Recheck landing and uncommitted edits under the task claim.|15 tests including a mid-sweep edit, reverted merges, missing lanes and a stale leftover.|454552af09|
|98adaae73e|T-14532 bounds the scratch control and each mutation by the remaining deadline. An expired run starts no command.|43 tests. A 40-file timeout fixture took 311 ms instead of 1,032 ms. Both refused proof.|98adaae73e|
|a0ae4e842d|Follow explicit folded task dependencies when ordering and admitting work.|11 tests. The dependency check held 64 additional queue entries on the paused snapshot.|a0ae4e842d|
|2cdc5dad48|T-14313 follows replacement tasks during blocked review, including archived folds. Cycles stay blocked.|56 tests including an obsolete capacity verdict.|2cdc5dad48|
|749970fc94|Keep later edits when an earlier model verdict arrives. Exercise the existing T-10905 status-only reblock behavior through the CLI.|42 tests. The race reproduced before the fix. A status-only change already worked.|749970fc94|
|ff2aadc211|Reject quick-merge results with no tests or a malformed success status.|21 tests. Three invalid result variants reproduced the earlier false accept.|ff2aadc211|
|f5ae4637b5|Serialize worktree registration and removal in the same process. The Git timeout includes lock wait.|12 tests including overlapping writes, an independent read and a bounded waiter.|f5ae4637b5|
|d11e19c6aa|T-14544 runs the entire selected suite on the merge. Above 40 modules, compare only failed modules on the base.|66 tests. A 48-file green comparison consumed 41.6% less child CPU at the median.|d11e19c6aa|
|362515f7eb|Apply one 1,200 s test budget across both sides, individual probes and reruns. Reject a late result.|Three tests verified the shared limit and expiry with concurrent workers.|362515f7eb|
|8902e87df3|Keep a timeout in a single-lane probe from blaming the lane.|Six tests for attribution, deadlines, wide checks and inconclusive results.|8902e87df3|
|4ff9ed6c15|Index resume selections by module. Distribute only applicable worker filters.|290 tests. Discovery on 4,609 names took 0.4551 s versus 56.5326 s with identical selection.|4ff9ed6c15|
|8681d88565|Separate the simulated SWE containers from the interpreter cache that outlived them.|The fixed-time patch failed before the change. 16 tests passed after it.|8681d88565|
|2c3afff1af|Use the plugin directory for source-adjacent bytecode even under an interpreter cache prefix.|57 supply tests and 58 index tests separately.|2c3afff1af|
|dc03f01615|Restart a test scan once only if the real source tree changed under it.|115 tests together after two failures from concurrent imports.|dc03f01615|
|2707091e75|T-13854 ported the simulated hub response from one file in T-13761. Check request order too.|80 agent and deployment fixture tests.|2707091e75|
|cefb1eb6cb|Use a clean disposable lane to test logical directory checks.|107 builder, focus and SWE tests including the cases named by T-14343.|cefb1eb6cb|
|19ce4d4fe1|Apply the existing command checks to the bigmodel runner.|26 command option tests including both argument spellings.|19ce4d4fe1|
|f623ddf42e|Refuse private request paths and bodies before sending through the HTTP connector.|27 tests on an isolated fake service.|f623ddf42e|
|bbcd484223|Use one ordered, validated list of lane IDs for approval and merge.|40 drive and option checks. Three malformed requests stopped before approval. Three inputs containing a duplicate became two IDs.|bbcd484223|
|3e296da861|Reviewed six outbound paths. Assert redaction before three simulated publishing transports.|48 tests with fake endpoints and mocked forge calls.|3e296da861|
|fa460820c0|Build one library inventory per class and discard it after the run.|49 tests in 27.8 s versus 48 in 64.5 s before the extra lifetime check.|fa460820c0|
|0341245ad3|Require passing checks for every tagged criterion on each batched request, including a user request dropped by an automatic join.|102 tests. Two false acceptances now fail closed.|Revert after b7e509046c. Keep proof logs.|
|b7e509046c|Surface unproved joined requests in next and the scorecard.|122 tests. Ten outstanding user requests restored to the read-only report.|b7e509046c|
|a8ced688cd|Preserve the pilot's actual verdict and arguments across a busy write.|41 tests. One erroneous charge removed. A wait now gets its one deferred write.|Revert after 5262813dbc.|
|5262813dbc|Cap project lock retries. Remember an interrupted pilot outcome by task and tip before spending on another review.|90 tests. Six attempts down to three. No second charge after a crash.|5262813dbc. Retain pending files for replay.|
|e8bebdc63c|Isolate a busy take-back and publish a recovery list only if the scan completes.|92 tests. Two of three lanes still returned under contention. No pre-launch charge.|e8bebdc63c|
|11b04eac76|Show the last hour of calls by backend and command with the project's shadow results.|84 tests. Saved logs matched the independent count of 79 calls, 17 loopback.|Revert after 210103f542.|
|210103f542|Reuse complete-line ledger aggregates for shadow counts and routing. Invalidate a corrected same-size record.|96 tests. Repeat status 322.638 to 6.442 ms. Corrected review escalation fell from one high finding to zero.|210103f542. New derived cache files are disposable.|
|9507405115|Record bounded exit categories for a shadow without token evidence. Skip its reference tests and review.|120 tests. Five empty-child fixtures made zero downstream grade or review calls.|9507405115|
|b9d383778d|Validate the corpus in the isolated child home and include setup in the time limit.|132 tests. The fresh fixture went from missing evidence to a recorded 131 cases with zero broken or drifted.|b9d383778d|
|aa2ab8e304|Give a comparison build the unsolved base. Use the reference tests for both and the same base to measure overlap.|133 tests. The simulated builder received the broken version. Both implementations passed the shared test.|aa2ab8e304|
|6db3ae2da8|T-11142 runs the candidate and reference tests in the offline job sandbox. No fallback when unavailable.|142 checks in 29.1 s. Real success and failure programs plus setup failure and timeout cases.|Revert after 3da8f42a8b. Keep shadowing off on hosts without isolation.|
|3da8f42a8b|Give each grade its own clean checkout. A builder's scratch and test-generated files cannot influence the other grade.|142 checks in 39.5 s. Both grades passed and only the original checkout remained.|3da8f42a8b|
|9f6f654964|T-14345 logs a proven check repair as a plan edit with the original, replacement and evidence.|38 checks. One accepted repair counted once, refused ones counted zero.|Revert after c326a65412.|
|c326a65412|Reject stale repair writes. On restart use the durable side of the logged repair.|51 tests. Four late changes protected. Interrupted intent and independently changed check both handled.|c326a65412|
|20ace5cfb7|T-4567 preserves readable Smith history despite damaged starts, invalid bytes and bad timestamps.|13 checks including two formerly broken views.|20ace5cfb7|
|47e0940cfc|T-4567 selects regular execution journals and skips invalid JSON records during resume.|26 checks. The 12-file fixture fell from 17.804 to 0.020 ms.|47e0940cfc|
|eb71b795fc|Group task briefs by path once per lane listing.|9 tests. Matching fell from 219.598 to 4.682 ms in the fixture.|eb71b795fc|
|d729bf433f|T-14398 keeps inspection aliases out of stale lock cleanup and rejects seven action options.|45 tests. Stale lock reported and preserved.|Revert after a0766641ff.|
|a0766641ff|T-14398 resolves a requested task before filtering text and JSON.|58 tests. An adjacent checkout no longer overrides the requested task.|a0766641ff|
|20112acaa9|T-14390 considers both paths of a rename and distrusts an unreadable diff.|20 tests. Three stale audit cases corrected.|20112acaa9|
|fd404af717|T-14390 refuses acceptance when Git hides tracked files or cannot read the index.|24 tests. Both flags preserved and no hidden edit passed.|fd404af717|
|d34c607201|T-14390 checks the original task revision and tip before setup and during binding.|33 tests. Five stale decisions rejected.|Revert after c505af2634.|
|c505af2634|Recheck redundant branches under the task lock and remove forced deletion.|24 tests. Three new loss cases prevented, plus checkout and squash coverage.|c505af2634|
|be4732f6dc|T-14381 waits for detached recovery and resolver children on a background thread.|97 checks. One waiter per launch.|be4732f6dc|
|cb6bf592d5|Pin history reads and hold both closing and cleanup on failed Git history.|71 checks including eviction, changed HEAD and two failed reads.|cb6bf592d5|
|0fe2cb75b4|T-14327 computes the prompt title and counts without building a complete status report.|155 checks. Median prompt time fell from 237.61 to 210.28 ms on 14,500 tasks.|0fe2cb75b4|
|a3537e7a44|T-12354 reuses an identical signed design refusal.|63 checks together with T-13150. Three attempts used one strong review round.|Revert after 30f14800ee.|
|b5d0058282|T-13150 recognizes Python packages tracked at the base revision during missing dependency checks.|63 checks with T-12354, then a focused replay after porting.|b5d0058282|
|30f14800ee|Keep escalation visible at the review limit even on a cache hit.|52 checks. Repeated and changed sixth attempts made no strong call.|30f14800ee|
|a95602da60|Stream Codex records from one open handle after checking the project.|53 checks. Peak Python allocations fell from 27,983.9 to 167.1 KiB on the transcript fixture.|Revert after d24612dd97 and b16033d7e7.|
|d24612dd97|Filter normalized calls and usage by field.|34 checks. The tool filter took 35.696 ms versus 76.645 ms.|d24612dd97|
|b16033d7e7|Skip repeated cumulative Codex usage while preserving pending calls.|68 checks. The accounting replay now matches the cumulative total exactly.|b16033d7e7|
|c5463df55e|Use session-specific compaction and question records in benchmark reports.|61 checks. Six supposed compactions became one real event.|c5463df55e|
|75efefbcee|Size cold whole-suite budgets by remaining classes and CPU slots.|62 tests. A 4,807-class cold fixture at two workers gets 14,421 s instead of 3,840 s.|75efefbcee|
|9717277a66|Keep the no-hint return value until there is a reason to intervene.|16 checks. One reminder on failure three.|9717277a66|
|5bca3cbb3f|Let diagnostic bisect skip quoted paths and binary data while keeping proof strict.|29 checks. A quoted neighbor no longer blocks attribution.|5bca3cbb3f|
|0d25ab075a|Expose freshness in the sample view.|7 dashboard checks.|0d25ab075a|
|62eb194c1d|Express both repair report caps in the shared format.|6 checks. Both caps remain 1500 characters.|62eb194c1d|
|d69003ec36|Reject unsupported exam requests before opening the answer directory.|4 checks. Invalid input opens no answer lock.|d69003ec36|
|6370819ce2|Use the current picture command and compare legacy Python module names directly.|50 rename, map and import checks.|6370819ce2|
|67519659dc|Pass task metadata to the process fixture and stop waiting on an exited wrapper.|10 checks. Wrapper class took 2 s after 80 s on the failing fixture.|67519659dc|
|ad2221f48c|Assert which file expanded the plan and that task scope stayed unchanged.|8 planning checks.|ad2221f48c|
|34f5c4a7d7|Make the simulated acceptance record the actual repaired tip.|8 checks, including refusal of a mismatched tip.|34f5c4a7d7|
|efe9908b7d|Exercise timeout recording with a ledger and a detached deadline separately.|2 checks. Only the project wrote stop and timing events.|efe9908b7d|
|b369016e1d|Prove the manifest version and code together in the two medium Smith fixtures.|Two single-outcome repairs finished in five scripted calls each.|Revert after cc4e82393f.|
|cc4e82393f|Give the large scripted write realistic input usage.|6 checks including rejection of truncated requests.|cc4e82393f|
|65430ef21c|Add the read-only inbox reconciliation view.|61 maintenance checks. All 818 visible IDs resolved to captured briefs.|65430ef21c|
|f5024b8569|Charge design checks to their distinct estimate category, project, task and reviewer role.|43 checks. Two simulated charges reached their own estimates. Reuse added none.|f5024b8569|
|d54ef7d3e0|Document production planning and UI review in the launcher inventory.|4 checks including both budget refusals.|Revert after f6b5e6a827.|
|f6b5e6a827|Avoid extracting unrelated source text in the launch inventory.|5 checks in 5.972 s. All 12 class tests in 13.924 s.|f6b5e6a827|
|1346fc7652|T-14316 verifies the three requested modules on the T-5015 branch and brings the stall report into the current CLI.|127 checks at fe9800dae9 and 239 integration checks.|Revert after 29bf2e8fab.|
|29bf2e8fab|T-5015 distinguishes inactive and parked work from quiet candidates.|22 checks. The paused replay separated 157 of 203 records.|29bf2e8fab|
|9937ae49a2|Keep missing project settings read-only and invisible to a Git snapshot in an isolated Linux job.|46 checks including worker close and three equal host and worker tree IDs.|9937ae49a2|
|0126186d58|T-13183 shares the live batch decision with replay, preserving lazy access to the base.|35 tests including timed-out batches, missing base and independent module failures.|Revert after ba5e538119.|
|ba5e538119|T-13183 pairs primary log stops with the dated stage ledger. It prints numeric durations and replays the policy.|63 maintenance tests. Four historical refusals reproduced. A further 26 checks covered T-13717 and T-12809.|ba5e538119|
|67db33887a|Exclude live or unverifiable workers from recovery, claims and launch.|71 tests in 59.3 s. Two old paths admitted a duplicate.|67db33887a|
|d6c40b5d9a|T-14252 gives the queue or preview and sync route for kept work. A person keeps control of the block.|105 tests in 57.0 s including renewed startup and Git ancestry.|d6c40b5d9a|
|3300db5733|Check the current assignment before resuming a retained path or recording a worker return. Recover missing metadata only for a task's own worktree.|118 tests in 95.1 s including detached lanes and runner handoff.|3300db5733|
|87b0f442b3|T-14381 adds a background waiter for the queue's detached close sweep.|21 tests in 15.8 s. One waiter for one launch.|87b0f442b3|
|de7c764da5|Include the 182 earlier first-parent revisions in inbox evidence.|64 maintenance tests. Four more task IDs have primary labels.|de7c764da5|
|e17c0cbc0c|T-3801 already rejects a second answer in second.resolve_dissent.|test_dissent.DissentSeveral passed in the 380-check selection.|Evidence only|
|ba5e538119|T-13717 named two close checks after the T-13430 merge.|HandCloseSelf passed both cases within the 26-test replay.|Evidence only|
|6328a850a6|T-14341 asked whether the fake planner still runs out of answers.|PlanAnswerNoKeyError passed in both trials.|Evidence only|
|6328a850a6|T-12330 reported four failures in the plan form.|All 29 combined planning tests passed with the extended deadline.|Evidence only|
|2a39741267|T-12809 gives a kept queue task's named worker the reason for retrying and a change of approach, once.|119 checks in 103.6 s. Fixture went from four unsuccessful launches to one verified repair.|2a39741267|
|6a69fc0bf8|Write the completed worker phase to the journal after failover resolves.|20 checks in 31.3 s. A restart skipped the completed step and reached verification once.|6a69fc0bf8|
|48f18bf020|Stop on the third identical post-work failure or use an already configured distinct escalation target. Preserve counts on restart.|170 checks in 169.1 s. The unchanged failure used three launches instead of four. Distinct failures still get the full repair budget.|48f18bf020|
|d519b95b5d|Skip unresolved dependencies in the retry picker and recheck under the landing and task locks.|104 tests in 151.3 s. Ready work received the single slot, even after a slow dependency read. A replaced wait stayed intact.|d519b95b5d|
|e5db9f1d62 through c69ad5bd1d|Reconciled 11 more equivalent refs. See LANE_REVIEW.md for each parent pair.|323 tests in 110.3 s. Identical complete tree after each merge.|No file delta. Branch from the selected first parent to review.|
|9268213f8f|T-3116 and T-6422 compare two local models on isolated Sampo recovery logic. See [the pilot](docs/LOCAL_EVAL.md#recovery-pilot--december-15-at-1715-utc).|67 tests. Both pilots stopped as registered. 37/48 individual repair checks, 0/8 complete repairs, 2,751 tokens including controls.|9268213f8f|
|b51625e021|T-12918 capture failing names, expected and received values for the current mod runner.|Eight targeted tests plus an isolated failure sample with two errors.|b51625e021|
|bf0361e64f|T-12918 introduce do mod-test with a disposable test home.|77 tests plus 273 real offline mod checks. Output fell from 316 lines to two.|bf0361e64f|
|2067e6ffd7|T-12918 introduce do chat-shot for a synthetic view with an unsent draft.|107 checks and two terminal captures with a stand-in. No live chat check during suspension.|2067e6ffd7|
|65042cdc11|T-3116 check both model residency and shift decisions without acting on them.|72 maintenance checks. The mixed model trial stopped after two controls when the first model was evicted.|65042cdc11|
|254aae5d57|T-3116 pair independent decisions on one resident model.|73 maintenance checks. Both models scored 9/12 in each mode. Correct decisions/s rose 15.3% on 4B and 32.1% on 9B.|254aae5d57|
|dfacf1f46a|Experiment with more complete groups of planner filenames. Reversed before integration.|103 focused and 75 maintenance tests. Visibility improved but model choices worsened.|Already reversed by c531791e79|
|191c0c6745|T-6422 compare pre-fix file choices at two prompt sizes on both installed models.|Two controls, 96 selection responses. See [file selection results](docs/LOCAL_EVAL.md#file-selection).|Remove the evaluation scripts with the associated tests if retiring the comparison.|
|c531791e79|Restore production prompt behavior after the file selection regression. Keep the alternative in the evaluation only.|102 focused and 79 maintenance tests.|Keep this reversal in effect. Reverting alone would restore the rejected prompt.|
|942a9ef2d2|T-5727 keep failed example and test identity in noisy worker receipts.|74 tests. A regression hidden by 200 progress lines now reaches the worker on the first check.|942a9ef2d2|
|f2a8107776|T-6208 omit orphan directory instructions in local plans.|139 tests and 80 maintenance checks. Median estimated input fell 6% at unchanged coverage.|f2a8107776|
|43cd2bf462|Test one correction guided by public checks in an isolated evaluator.|83 maintenance checks. Both [trials](docs/LOCAL_EVAL.md#one-correction-from-public-checks) stopped early.|43cd2bf462|
|3c04e238a4|T-4104 compare complete headings for clipped filings and the full reason for a missed check.|173 tests. Two distinct tasks survived and a repeat reused the correct one.|3c04e238a4|
|ac7e72385d|T-6208 stop rescanning long identifiers in adaptive planning.|Four checks. A 30,000-character miss fell from 2.187 s to 0.367 ms median.|ac7e72385d|
|edc4983f4a|T-6208 avoid sorting unused groups of archived tasks.|133 tests. All 760 ordered candidate lists matched before and after both speed changes.|edc4983f4a|
|b9496250f2|T-6208 recover contract paths from a dropped local directory block.|133 planner checks and 86 maintenance checks. Full edit coverage rose 267 to 325 of 608 in the short view.|b9496250f2|
|431b898be9|T-6422 test selection with an explicit adjacent check and hidden source changes.|87 checks plus [two local trials](docs/LOCAL_EVAL.md#recover-a-named-test). Joint hits rose from 0 to 7 across 22 selections.|431b898be9|
|dd879a03d3|T-6422 derive advisory source paths from the committed test's imports if no implementation scope was given.|144 tests. The two suggestions covered every edited source on 13 of the 15 retrospective fallback cases. Only one set was exact.|dd879a03d3|
|714930a9d4|T-6422 compare local planners with and without those source suggestions.|88 maintenance checks. [Joint selections](docs/LOCAL_EVAL.md#source-suggestions-from-named-tests) rose from 7 to 19 of 26. No exact implementation sets.|714930a9d4|
|c8086b10ff|T-10493 isolate the on-disk catalogue test from the installed package.|Reproduced read-only failure, then 50 tests passed on a read-only checkout.|c8086b10ff|
|35c29d5ec3|T-10493 keep the real project adapter out of the temporary registry.|Four order-dependent errors reproduced on the prior build. All 123 tests passed together read-only, then 123 passed with the installed-path runner.|35c29d5ec3|
|7194016f27|T-10570 Serialize setting changes with pins and restore the old pin on refusal.|153 tests, including four reproduced failures.|7194016f27|
|4a999d7212|T-10568 Validate history and check the full undo batch under one lock.|183 tests including stale values, gaps and legacy reference rows.|4a999d7212|
|e63ea32072|T-10571 Add preset previews and grouped application. Refuse duplicate keys and private references in share codes.|214 tests including two reproduced failures.|e63ea32072|
|eec01f7157|T-10564 Check risk and budget caps before preview, undo and commit.|218 tests including four reproduced failures.|eec01f7157|
|fae5836ef9|T-10566 Use one bounded budget file lock and preserve unreadable state.|277 tests including five reproduced failures.|fae5836ef9|
|841b6460ec|T-8474 Record the effective weekly stop increase when clearing a lower override.|278 tests including the 60% to 80% case.|841b6460ec|
|f645f630c1|T-13709 Remove process signalling from batch acceptance.|70 batch and process lifecycle checks. Unexpected background work holds the batch.|f645f630c1|
|3eb11bf7d0|T-10566 Bound pin and settings file lock waits.|222 checks including lock order and simulated contention.|3eb11bf7d0|
|a64efaae63|T-10566, T-10568, T-10571 Register the [local configuration command](docs/config.md).|316 command, wiring, budget and settings checks.|a64efaae63|
|4c5aaef2b0|Match a planner's input again at the write and verify the saved task before attaching its files.|185 checks including three stale interleavings and a pre-scoped control.|4c5aaef2b0|
|42df90f83e, 01d630bb76|Measure file selection and structural plan quality independently.|93 maintenance tests and [two local comparisons](docs/LOCAL_EVAL.md#file-selection-on-an-already-planned-task).|01d630bb76 then 42df90f83e|
|424458d0cd|T-10569 Local settings page with active-store controls.|359 checks on the final tree plus 360 and 960 pixel views.|424458d0cd|
|e646e7d945|T-13554 Reconcile the seven reviewed settings commits.|Resulting tree identical to 424458d0cd. [Merge record](docs/LANE_REVIEW.md#december-15-at-1845-utc).|No file delta to undo. Revert the relevant implementation commit.|
|8dcc682e31|Use valid JSON for tool-free local planning and reject literal example fields.|247 planning and scheduler tests plus 93 maintenance checks. [Measurements](docs/LOCAL_EVAL.md#complete-plans-with-a-valid-json-example).|8dcc682e31|
|e0d623218f|Grade five public examples in a batch, keep exceptions distinct from null and check nested numeric types.|96 maintenance checks. Median 73.82 to 14.49 ms across 24 batches.|e0d623218f|
|e0380567e1|Retain usage for interrupted helper evaluations.|97 maintenance checks, all 10 responses in the two stopped runs accounted for.|e0380567e1|
|8492fe6ae2, 6264d91ddf|T-6476 runner follow-up. Route a missing test to the chosen worker. Distinguish repeated and changed failures.|159 worker, timing and verification checks. Two worker turns, then independent verification and review.|6264d91ddf then 8492fe6ae2|
|61767d0a04, 445a15e488|T-3868 worker skill fallback and exact named skill priority.|17 listing checks then 60 skill checks. See [baseline](docs/BASELINE.md#worker-context-and-grading).|445a15e488 then 61767d0a04|
|b41fc78983|Test a complete public contract in a single local call.|98 maintenance checks. Both models solved 2 of 4 [helpers](docs/LOCAL_EVAL.md#helper-contracts-and-accounting-december-15-utc).|b41fc78983|
|bb345cef26|Respect planner backoff on a preflight refusal without a debit.|Six focused tests. Five attempts fell to one under a fixed budget refusal.|bb345cef26|
|cb47c4da1e|T-5442 idle planning waits. Check for new work at the 30-second pool cadence and retain later retries.|172 planning and scheduler tests. Two earlier deadlines spend two waits and leave a third available.|cb47c4da1e|
|962b604c7c|Distinguish an occupied local planner from a failed task attempt. Transfer the recheck timer when the runner hands off.|12 focused and 220 related checks. First capacity retry in 30 s instead of 1,800 s.|962b604c7c|
|c44ea59cb1|T-12696 integrate the Factory dashboard, including phone chart scaling for T-12790, bounded refresh and part of the T-13537 visual review.|69 browser and integration checks plus 49 design and view checks. All on the exact proposed merge tree.|git revert -m 1 c44ea59cb1|
|2b6ec13095|Skip model comparisons if ancestry cannot be read. Keep branches when cleanup cannot establish ancestry.|Two failing examples reproduced before the fix. 151 tests passed after.|2b6ec13095|
|4d17147568|Restore the settings log after the Smith journal reader regression. Retain stricter event validation for Smith.|Four log tests failed before. All 143 settings and history checks passed after.|4d17147568|
|6a285a1481|Track HTTP requests in the strict local terms inventory.|49 checks with a fake service including refusal on unreadable configuration.|6a285a1481|
|b12eafeee9|Ignore dead sessions whose process number was reassigned.|One failing example before. 33 stall and liveness checks passed.|b12eafeee9|
|3ccbba0e7a|Assert lock-free prompt reads on both session start and prompt submission, including absence of full ranking on a focused prompt.|61 checks.|3ccbba0e7a|
|889fc13e5b|Distinguish the hunk proof control timer from any allowance for inherited failures.|38 proof and inherited failure checks.|889fc13e5b|
|d8ecb743bf|Check both tied and different inbox timestamps deterministically.|28 relationship checks.|d8ecb743bf|
|d9f7bf3f7c|Assert dispatch order, number of actual closes, result order and final states independently of thread start order.|84 landing checks including a forced two-round close.|d9f7bf3f7c|
|6ba124eca5|Refuse a builder brief copy outside an ignored worktree path. Protect a tracked fallback.|15 brief path checks.|6ba124eca5|
|b6f32c391b|Review write locations, remove two obsolete entries, enforce exact targets for 16 functions and keep the unclassified threshold.|53 inventory, local terms and brief checks.|b6f32c391b|
|343818eb96|Keep dependencies on active work in other lanes visible to the lead. Identify the blocker when no other task is ready.|Five failing selections before. 35 checks passed. The captured state contains 84 differing eligibility assessments.|343818eb96|
|e0ae9cd7e8|Reuse the inbox ranking during one lead selection. Preserve a distinct unboosted ordering for small batches when required.|48 checks. Median 73.330 to 28.655 ms and p95 87.652 to 36.305 ms on the fixed workload.|e0ae9cd7e8|
|ae3cc8c0b5|Keep assigned work out of batch suggestions and refuse it at admission under the project lock.|76 checks. 80 eligible assigned tasks fell to zero in replay.|ae3cc8c0b5|
|e9923292e8|Check current batch member dependencies on dispatch and surface circular waits through batch owners.|104 checks. Account for 22 additional distinct holds across seven planned batches.|e9923292e8|
|91e29ec53f|Refuse proposed batches that create a circular dependency, including two interacting proposals.|91 tests. Three cycle regressions reproduced before the fix.|91e29ec53f|
|2803445907|Show the batch waits and a possible split with all final verification steps retained. Read only.|103 maintenance tests. One 35-unit cycle falls to zero in simulation.|2803445907|
|18e43efd04|Check for recovery work before loading lanes on an active Stop and read stuck calls before asking Git for their project.|100 tests. Warm Stop median fell from 80.575 to 64.530 ms.|18e43efd04|
|643218503c|Suppress start commands for urgent work held by another batch, pending approval, retained work or open dependencies.|56 tests. 23 possible recommendations reduced to five.|643218503c|
|dd3ab37c9d|T-14459 Exercise a failing assertion edit and four new failures after a green cache.|11 tests. Both red runs saw the failing methods in both scenarios.|dd3ab37c9d|
|f8dab5d8ed|Share machine CPU tick reads between measurement and the dashboard without a dashboard import from Stop.|73 tests including the live timing benchmark. First Stop median fell from 144.675 to 126.375 ms.|f8dab5d8ed|
|a1576bc6ea|Stop checking candidate briefs once the drive identifies the best background offer.|101 tests. One or two landing checks instead of 1,818 with the same selection.|a1576bc6ea|
|ec4eeffecc|Share explicit merge, batch and revert history between close hints and the scheduler.|106 tests. Same history IDs on full, repeated and incremental reads.|ec4eeffecc|
|da6b46444a|Use the worker's placeholder refusal when grading plan structure.|Four false positives reproduced. 103 tests passed.|da6b46444a|
|fedca2544e|Measure a focused file selection prompt against the current complete worker prompt.|104 tests. No production routing change.|fedca2544e|
|aa16ecb1ad|Read dependencies as the drive reaches a task and reuse the index in that decision.|155 tests. An active decision with simulated gates fell from 4.488 to 1.071 ms.|aa16ecb1ad|
|0877e0e91f|Make Stop's four rebuildable caches atomic without synchronous disk waits.|75 tests. First Stop median fell from 132.92 to 102.82 ms.|0877e0e91f|
|0d78622013|Constrain the file selection experiment to the supplied candidate paths.|105 maintenance tests. Offline model evaluation only.|0d78622013|
|09db6dcab0|T-10744. Observe the verifier's actual progress before interrupting a worker with an old queue.|49 checks. Reset on turnover and observation gaps.|git revert -m 1 09db6dcab0|
|00537d722a|Apply the same observation to the registered job for the queue worker.|58 tests including dual registration, a separate job and a young queue.|00537d722a|
|57cb027ad5|Name queue age, observed stall and registered job runtime separately.|53 tests. A 34 h backlog used to be reported as worker time for a job that ran 4 h 40 min.|57cb027ad5|
|6ce7266855|Use the imports referenced in a named regression to rank inspection hints.|116 planner checks. The first implementation plus named test matched 11 of 13 reference sets, up from nine.|6ce7266855|
|1e68ec96dc|Keep checked paths near the front of group and direct planning windows.|132 planner checks and 105 maintenance checks. All 24 replays retained every checked path.|1e68ec96dc|
|572fb66028|Accept groups of reviewed commits when finding references for held inbox tasks.|106 maintenance tests. Two prior references recovered. No change to acceptance.|572fb66028|
|664c244e75|Remove type and size tags from model questions, examples and held-out project inputs.|131 checks. 229 of 858 held-out questions exposed a leading work tag before the change. Zero afterwards.|664c244e75|
|6087ee43ee|Require untagged exam results for new route decisions.|44 checks. Both stale promotion paths reproduced before correction.|6087ee43ee|
|0d3d5f263d|Split intake tasks once and reuse the request text for both decisions and retrieval.|30 checks. Same benchmark input at a median 20.439 ms instead of 40.671.|0d3d5f263d|
|1373a16eee|Close test file handles in model tests.|44 checks. Unclosed-file warnings fell from six to zero.|1373a16eee|
|4fb42a8a46|T-6153 Add sampo cost --tool-price with resume-aware aggregate counts.|26 checks. The resumed fixture charged four writes instead of eight.|4fb42a8a46|
|78a8e31f0f|T-6582 Replace or append one Python definition by name, including validation before writing.|68 checks. Wrong names, invalid code and ambiguous modes leave the file untouched.|78a8e31f0f|
|7172c4a446|T-6583 Compact examples for the lead and builder without a startup index scan.|261 tests. The builder card fell from 855 to 240 bytes. SessionStart stays within its cap.|7172c4a446|
|157e27f649|Count help lookups per main and subagent transcript with scripts/sampo_pipeline.py --lookups.|107 checks. 398 direct lookups across 544 transcripts in the baseline day.|157e27f649|
|929075430d|Paired replay of four historical edits in an isolated guest.|Run 3b01feb6f4 or later for valid runner extraction. No use in production.|929075430d after 3b01feb6f4|
|b2078445cd|T-8142 Exclude blocking notes identical to the recorded base.|25 checks passed. One of 28 old alerts was inherited.|b2078445cd|
|3b01feb6f4|Correct Python source line extraction and calibrate the edit path itself.|All four controls and 111 maintenance tests passed.|3b01feb6f4 after 40f096ee24|
|40f096ee24|Measure an explicitly assigned insertion separately from a full repair.|112 checks and four passing reference edits. One of eight model insertions passed both tests.|40f096ee24|
|5aaa1c0040|T-5661 Register background ships before execution. Preserve --check and the normal grant and pause checks.|135 shipping and registry tests, local fixtures only.|5aaa1c0040|
|7e9869a774|T-8257 Close a stale test file before testing oversized brief refusal.|Three recovery and refusal checks without a warning.|7e9869a774|
|0f2d31c6ce|T-5223 Record concern hold IDs in the project ledger without waiting on a busy writer.|36 checks, including a simulated I/O failure.|0f2d31c6ce|
|df787474ea|T-4109 Compare local CPU predictions of type and tier with rules in a read-only exam.|116 tests and two overlapping groups of 858 requests.|df787474ea|
|00681b959f|Seed the model exam fixture without hundreds of repeated captures.|117 tests including an equivalence check. Elapsed 136.7 to 31.7 seconds.|00681b959f|
|5f35b88884|Ignore stale ranking evidence and avoid scanning paths between atomic writes.|31 tests including concurrent claims, changed scores and one path scan for seven records.|5f35b88884|
|bea67bce90|Keep daily model ranking out of the Stop sweep.|49 tests. Only the timer may initiate the daily model pass.|bea67bce90|
|aecbdb33cb|Expose enabled but inactive schedules and record the state of the local decider.|3 timer tests and 113 maintenance tests. Both real timers were inactive.|aecbdb33cb|
|489c76f4f6|Reduce ranking batches after a timeout or empty reply. Persist repeated failure and resume state.|56 tests. Three calls in four simulated days. No fourth call before an explicit resume.|489c76f4f6|
|e0508fdda5|Isolate test captures and allow daily batching.|178 tests. With a fake CLI the 11 immediate calls fell to zero in daily mode.|e0508fdda5|
|ce8a8779c0|Reject fractional, boolean, duplicate and unexplained model decisions.|39 tests. An invalid noise flag previously dropped a fixture.|ce8a8779c0|
|afe19df712|Apply the backlog's protected set during ranking.|85 tests. All four previously dropped test tasks survived. The live census found 186 exposed requests.|afe19df712|
|e0b7a518f8|Share the path parser without loading worker management.|67 tests. Median first extraction fell from 27.77 to 0.17 ms.|e0b7a518f8|
|5beb13d930|Use physical source lines for the builder and reviewer.|9 tests and six source files with extra separator characters. 896 misplaced definitions fell to zero.|5beb13d930|
|6443430e89|Complete the related API excerpts and indent the sample correctly.|114 tests, four paired calibrations.|6443430e89|
|0bb741f369|Compare two prompt lengths on the same insertions.|115 tests. See LOCAL_EVAL for the loss and gains on two models.|0bb741f369|
|041359df51|Prioritize named helpers and stop filling the list with duplicate names.|27 tests and 96 further real requests. Named references retained rose from 7 to 165 of 167.|041359df51|
|d4ed1630e9|Avoid repeated Python parsing in the return check. Skip the inventory walk when reuse is explained.|30 tests. Identical ordered output across 856 files. 53.35 to 4.97 seconds.|d4ed1630e9|
|fa0fca2af6|T-5187 Normalize equivalent openings before applying admission rules.|16 tests. A read-only replay found 2,270 additional eligible records.|fa0fca2af6|
|3961daa20e|T-5178 Reuse derived counts across appended records.|246 checks. Status took 85 ms warm on 88,551 rows. See BASELINE for cache limits.|3961daa20e|
|43ab4c7983|T-5185 Bound generation and preserve outstanding replies.|251 checks after restoring partial report compatibility.|43ab4c7983|
|3cb566bc08|T-5181 Count selected idea events across archives.|126 checks covering metrics and events.|3cb566bc08|
|177234c23c|T-5189 Carry original grid and matching current grades.|20 checks with isolated imports. Revert the next change first.|177234c23c|
|4907b11d44|T-5189 Reserve picks briefly under the draw lock and release the lock before inference.|37 checks through the installed runner, including competing picks and failed calls.|4907b11d44|
|0027ac02b7|Escalate repeated local outages after three attempts.|42 checks. Scheduled wait fell 450 to 90 seconds.|0027ac02b7|
|d4049032f6|End a fill on a busy store and account for unsaved batches.|28 checks. The contention fixture took one round instead of three.|d4049032f6|
|e1c129e16e|Read each input once in a locked idea pass and forward successful verdicts.|294 checks. Median 2.546 to 0.702 s in a 20k fixture.|e1c129e16e|
|b19cd5caca|Read project worker costs and repeat assignments. Revert after 58001572e8.|224 checks and 12 follow-up cases, including shared charges.|b19cd5caca|
|58001572e8|Count confirmed worker returns and direct merges separately from holds.|306 checks with serial and parallel sessions.|58001572e8|
|aee55d38ef|Compare ranking methods on the same cases with shared vector computations.|126 checks. Keep search defaults unchanged.|aee55d38ef|
|091c6c5539|Evaluate source retrieval at the parent of each historical fix.|120 maintenance checks. Existing order stayed ahead.|091c6c5539|
|a678856193|Reserve paid idea calls across concurrent launches.|277 checks. Local calls still bypass paid reservations.|a678856193|
|b7e1e9504d|Keep the source of a tagged charge for both budgets.|51 checks. Historical builder spend recovered in reports.|b7e1e9504d|
|862a25af1e|Apply the lower of job and operator caps to idea calls.|38 checks. The job tag cannot raise the limit.|862a25af1e|
|e511d93f63|Give brainstorming, research and file selection a project.|194 checks. Missing project tags stay unknown in history.|e511d93f63|
|3ab82d6b3f|Check the judge budget and mark timeout estimates.|42 checks. An unpriced timeout leaves the decision open.|3ab82d6b3f|
|938ef244b8|Reconcile a detached builder once against its recorded launch.|243 checks. Keep pending receipts for reconciliation before rollback.|938ef244b8|
|b3c2f0e81a|Read complete daily and contract windows.|152 checks. A full 76-day scan takes longer.|b3c2f0e81a|
|eaccac51f4|Join each fixer launch once to a landed task and exclude its duplicate lead replies.|307 checks. Older unmatched receipts stay separate.|eaccac51f4|
|949a21494c|Count local model calls in card chains at the executing step.|366 checks. Cached and test-only calls incur no new tokens.|949a21494c|
|bb44548c59|Separate questions blocked before display from user dismissals.|105 checks. Refusals survive a ledger failure.|bb44548c59|
|fddfc8d04c|Disqualify timed-out or incomplete build scores. Require the winner's checks again at pick.|43 race checks and 6 focused checks. Discard legacy scores on read.|fddfc8d04c|
|0c0d189d46|Stop duplicate candidates after three occurrences and journal the rejected edit for a replan.|65 checks. Eight identical candidates now take one test copy.|0c0d189d46|
|8de1f38516|Retest complementary Smith edits within the current candidate count.|69 checks. Combining edits requires a strict superset of individual passes.|8de1f38516|
|18dcf623df|Preserve chat turn order during a replan and report the failed check numbers.|69 tests. Reproduced adjacent user turns and eliminated the pair.|18dcf623df|
|9e766b6bb0|T-12823 adds one bounded search for a repeated small-model failure on unpriced loopback.|124 tests. Scripted repair reached a verified pass in round two.|9e766b6bb0|
|d77702a94c|T-12825 removes shared startup instructions from the short builder contract.|41 tests. Four contract sections used 399 fewer estimated tokens.|d77702a94c|
|be9d6a2ae0|Retain ambiguous or paid charges in a mixed CLI receipt.|62 tests including malformed cost shares and route conflicts.|be9d6a2ae0|
|257504f66f|Refuse paid launches against unreadable limits or an unreliable spending window.|90 tests including an earlier torn line outside today's budget.|257504f66f|
|fe48727c3d|Share daily capacity among reserved review, generation and exam jobs. Sum actual estimates.|107 tests. Three observed excess admissions fell to zero. Wait for held reservations to clear before reverting.|fe48727c3d|
|a7f04bd822|Keep specific hold reasons through pool exclusions.|22 hold and log tests. The three-job fixture keeps both causes.|a7f04bd822|
|fa8e3a594a|Distinguish a wait on an active lane from an explicit skip.|52 scheduler checks. Runnable count stayed zero in the blocked fixture.|fa8e3a594a|
|2b1faf6e87|Explain the automatic and manual remedies for 32 scheduler reasons.|54 checks, including static inventory of emitted reasons.|2b1faf6e87|
|bd0c50d7a3|Expose the latest recorded queue holds in full status and JSON.|34 checks including torn and oversized input.|bd0c50d7a3|
|054d98582f|Publish the queue and inbox once per scope derivation pass.|53 checks. Six tasks produced one render of each view.|054d98582f|
|13516cd546|Refuse a stale scope write and let the current task try again.|59 checks plus three focused checks after the tier guard.|13516cd546|
|2638cd20a9|Report how many failed checks were left out of short repair prompts.|LeftOut and a live fixture of the repair loop, five checks.|2638cd20a9|
|d6d7d1fdb3|Restore both compatibility imports for the CPU intake tools.|16 alias and intake tests.|d6d7d1fdb3|
|3ae4872554|Link both intake modules to their existing file map.|33 documentation checks. Undo before removing the aliases.|3ae4872554|
|e254f8ad0e|Close the test counter file after use.|Merge fixtures no longer leave counter files open.|e254f8ad0e|
|5e50eaccca|Check the actual merge lock and time each reused full check.|Two lanes closed with zero additional gate runs after the train.|5e50eaccca|
|757c9a5429|Stop older linked-test results overruling a newer incomplete run.|87 tests, including an end-to-end close that now runs both linked tests.|757c9a5429|
|5adb74c13d|Read the same bounded gate history for full, linked, path and failed checks.|113 checks. Both recent green and failed receipts survived 4,000 unrelated events.|5adb74c13d|
|f2645ce1e7|Apportion compact planner excerpts across all members of consolidated requests.|119 planner checks. All 330 excerpts list every member in both formats.|f2645ce1e7|
|f7db7f6363|Recover limited planning hints from matching dropped records.|148 checks. New file and test candidates never write scopes or evidence.|f7db7f6363|
|757f296e8a|Cache committed symbol names per revision and file.|18 prefill checks, including failed reads and a real commit.|757f296e8a|
|310c18f677|Index potential test paths once per group.|196 checks. The replay produced identical suggestions.|310c18f677|
|2ebe1bb55c|Limit local fill batches by estimated prompt and reply space.|192 checks. In a 4K replay, zero context deferrals across 283 inputs.|2ebe1bb55c|
|8d6ca72c60|Integrate T-14384 including damage warnings, partial appends and the origins test.|126 checks on the exact merge tree before integrating it.|8d6ca72c60 (merge, parent 1)|
|c700f3a36a|Stop a zero-byte append and preserve intervening records.|109 checks including partial success and disk exhaustion.|c700f3a36a|
|a7e6d7417c|Validate the fixed-length link separately from the full event payload.|135 checks and six matching full scans.|a7e6d7417c|
|eea99c99ff|Ignore malformed acknowledgment key containers.|Four focused tests including chunked acknowledgments.|eea99c99ff|
|3cced597a6|Display accepted damage separately and identify the need for independent evidence.|139 checks and the real read-only verifier, exit 3.|3cced597a6|
|9695845222|Include local router attempts and protect activity reads from malformed and redirected files.|109 dashboard and panel checks. Matched 20,934 generation requests.|9695845222|
|3d167ccb71|Provide real station history, including inconclusive tests and context measurements.|127 Python and 275 offline UI tests.|3d167ccb71|
|103c90d6e3|Reconcile per-lane outcomes from the terminal workflow archives.|124 script checks and both wave 3 archives.|103c90d6e3|
|c99064ae76|Restore local changes by immutable Git object and preserve conflicting or mixed backups.|59 checks, including 8 shared-stash tests.|c99064ae76|
|8bf4f83213|Compare named-test and numbered implementation requests to the direct planner.|Nine evaluator tests and two completed local comparisons.|8bf4f83213|
|17a5dbc556|Include test module and test method rankings as no-model controls.|Ten evaluator tests and 26 offline selections.|17a5dbc556|
|0cc814ac09|Restore the config command in the settings and feature indexes.|26 checks.|0cc814ac09|
|b3c508c615|Add sampo runway with shared ordered proof and a conditional estimate.|132 checks, 40 unproved closes earned zero credit.|4ae38b046b then b3c508c615|
|cf60bc31c4|Use the CI failure cause to identify a recurring failure.|22 checks including a different class on the same workflow.|e9c14e1391 then cf60bc31c4|
|4ae38b046b|Base strict backlog flow, duplicate threshold and alarms on verified deliveries.|182 checks after restoring ordinary reporting behavior. The replay threshold fell from 90 to 4.|4ae38b046b|
|e9c14e1391|Retain the original job identity when unrelated alerts share a brief.|Three focused checks and 138 combined checks.|e9c14e1391|
|5d8c8419a3|T-13538 prevents full or named test launches below the 9 GB scratch floor after cleanup.|106 checks. At one byte below the threshold both paths now exit 75 before discovery.|5d8c8419a3|
|27f666cadc|Send reviewed discoveries without criteria to the planner after higher priority requests.|122 checks. A reviewed item reached the task plan command. Raw discoveries stayed out.|27f666cadc|
|f298ed7351|Inspect new inbox work on hourly ticks after one day or ten arrivals. Join only exact, unowned discoveries.|141 checks including restart, pause and three matching failures.|616e9177e9 then f298ed7351|
|616e9177e9|Index kept items once after all joins.|The first sweep on a copy of the inbox fell from 3.86 to 1.48 seconds. 333 integration checks passed.|616e9177e9|
|19f9e6ac15|Integrate six fixes for lane help, Cargo output recognition, release notes and explicit PR scans.|333 checks. See [branch notes](docs/LANE_REVIEW.md#december-16-utc--two-assistants-and-interrupted-work) for individual commits.|Merge 19f9e6ac15 with -m 1|
|43db5a3ff3|T-5646 supervises an explicit local handoff after a serial usage wait. Continue only with fresh proof.|141 checks. One fixture task went through the CLI and was counted once. Unproved results received no credit.|Merge 43db5a3ff3 with -m 1|
|d501457de8|T-13538 fills missing steps under existing acceptance checks and rechecks the owner before writing.|212 checks. Scoped and unscoped examples went from captured to planned. Blank and uncovered steps were refused.|d501457de8|
|b158e6ab72|Reserve the whole tower round under the daily share. Only actual costs enter the ledger.|175 checks. Reproduced 12 failures on the old branch. The $0.20 example now reads $0.20 instead of $0.45.|b158e6ab72, keep towers off with the old writer|
|6327584f45|T-10925 applies the shared summary flag to Sampo Claude workers.|334 checks. Live token savings remain unknown.|e2d841c12e|
|862ed1191e|T-13902 reports exhausted output on native thinking-only cuts.|98 model checks, including a server ignoring the thinking switch.|862ed1191e|
|b020688567|Add opt-in native routing on other Ollama ports, retain GPU scheduling and preserve incompatible options through the compatible route.|113 checks including request paths, arguments, option retention and the local off switch.|b020688567|
|aadd1ec1de|T-10930 warns on a parseable imminent expiry from an existing Claude result. No auth status lookup or date cache.|209 checks. A cached doctor probe stays silent, a fresh synthetic result warns.|931d7892f6|
|0cc070dcaf|Restore task focus, recover a missing lane without deleting its checkout, combine task edits and notes, and separate landed asks.|200 checks. Includes changed owner and reappearing path cases.|Merge 0cc070dcaf with -m 1|
|6dc5e152ab|T-13902 accepts two spellings of the file content argument when the alternatives agree.|171 checks including a scripted Smith edit and close, ambiguous aliases and a truncated write.|6dc5e152ab|
|2c8d553641|Strict close requires a result and check for each original request in a consolidated brief. Count the parent once.|246 tests. An unrelated successful command no longer closed the two-request fixture.|2c8d553641|
|94049727eb|Reserve output space for each missing check in a local planning group.|205 tests. At 8K the replay went from 283 underbudgeted tasks to zero, with 16 more requests.|94049727eb|
|dd0599c152|Give the local planner a single sanitized copy of existing fields. Refuse secret-bearing fills.|257 tests. At 8K the same 62 requests used an estimated 11,186 fewer input tokens.|dd0599c152|
|5dbd805811|Check project attribution for both research calls using a stub.|36 passed. No live research call.|5dbd805811|
|369ba60e03|Use the current recovery note and consume both aliases before worker lookup.|78 passed, including a previously stale note.|369ba60e03|
|6643020f97|Require independent confirmation of local changes, bound local review rounds and judge declines from the reviewed diff. Disambiguate same-named reader modules.|150 passed. Offline fixtures only.|Merge 6643020f97|
|6f4ad11237|Show names on startup. Keep routine descriptions on demand.|67 checks and 41 on the combined revision. The line fell from 260 to 98 bytes.|6f4ad11237|
|4bfd98a0ba|Verify the shared three-outage stop in card generation. The earlier runtime repair was 0027ac02b7.|Eight checks. Three calls and 90 seconds of simulated waiting.|4bfd98a0ba|
|ccb90b2d52|Recover T-6864 diagnosis, verified fix pointers and solving measurements. Register the commands. Scope dashboard reads and chat preview home access.|131 passed. No inference or signed-in preview.|Merge ccb90b2d52|
|9b02b573c3|Keep five writers under project state, refuse linked promotion locks and leave alternate input stores read-only.|144 passed. Unclassified limit tightened from 225 to 224.|Merge 9b02b573c3|
|df16208c7a|Check actual requests for scoped verification and matching receipts.|11 passed with unavailable-scope and failed-child cases.|df16208c7a|
|04d703c976|Test the prompt on a benign copied command and denial on the original restricted command.|12 passed. No guard change.|04d703c976|
|5a928c79d1|Close the locked session store reader before writing.|12 passed with both handles closed and no resource warning.|5a928c79d1|
|0a70b541bd|An empty tool list simulates unavailable executables without relying on an absent filesystem directory.|10 passed even with the sentinel path present and rg installed.|0a70b541bd|
|4f3d65d0bb|Use the current brief for explicit closes too. Both reports explain lost proof and read archived statuses.|41 integration and 129 maintenance tests. Both reports found 27 verified of 244 distinct done in seven days.|4f3d65d0bb|
|2beb80d6c2|T-12766 builds both factory units and the installation warning from one snapshot. Only variable names reach the warning.|19 focused and 549 broader checks. The mirrored data-folder name was previously absent from the note.|2beb80d6c2 with reviewed factory rollback below|
|c986cc05c1|T-12776 applies the byte ceiling to the complete normalized report.|32 passed. The previous two overruns now fail and the prior snapshot stands.|c986cc05c1 with reviewed factory rollback below|
|31f6684a4b|T-10617 verifies the effect of a project role downgrade on deployment and rollback.|17 passed. Both requests require the current project permission.|31f6684a4b|
|3a6f7dd250|Provider file operations share a directory check and preserve collisions, linked and ambiguous files.|244 combined checks including the two earlier factory fixes.|Merge 3a6f7dd250 with reviewed factory rollback below|
|bffe9fa22c|Recorded the local factory source review of all eleven changed files since the prior entry. Protected-branch approval remains outstanding.|221 passed against the actual build base d2e03d598f. Includes the shipped record and record edit checks.|bffe9fa22c with reviewed factory rollback below|
|1d14bdcfe8|Index proof across the ledger and expire suggestions at 28 days. Keep only proof state and task identities.|79 passed. The first 681-entry replay improved from zero to five suggestions and 8.53 to 7.29 seconds.|1d14bdcfe8|
|3a9cc8540c|Retry an unavailable test read on the next planning step. Keep caching successful reads.|20 passed. One miss and two successes use two reads.|3a9cc8540c|
|16e746e93f|Measure which files named test modules suggest on their parent trees.|11 passed. Missing files are reported separately.|16e746e93f|
|b791401932|Resolve nested Sampo imports into tracked implementation candidates.|49 passed. First-two coverage rose from zero to 96 of 99 nested cases. Top-level coverage stayed 103 of 117.|b791401932|
|2cd1d41f42|Reuse the syntax traversal in each Python state scan.|419 checks passed. The regression covers read-only and written names.|2cd1d41f42 after dc25121b0d|
|d1e50d72bc|T-12808 tests quoted search expressions alongside an active glob.|The previously missing named test passed with four cases.|d1e50d72bc|
|723d3778f4|T-14317 checks worker advice against Ward and the state environment rule.|139 passed including the stale, copied and linked runner cases.|723d3778f4|
|dc25121b0d|Check the working directory for bare strings once per scan.|457 passed. Directory changes and resolution errors are covered.|dc25121b0d|
|21c944bb81|Screen committed Sampo runners without starting them.|Eleven lane tests passed including missing files, links and local edits.|21c944bb81 after 289db03c61|
|289db03c61|Read runner metadata together.|Identical output across 754 registrations, 84 Git commands in place of 837.|289db03c61|
|f6b9c9087d|Keep whole criteria checks in bounded worker summaries.|No partial commands in the replay.|f6b9c9087d after 69f33a77c7|
|69f33a77c7|Hand Smith one guarded task snapshot.|313 targeted tests, every missing path has a lookup.|69f33a77c7|
|69d9473b53|Yield repeated unchanged audit waits.|38 and 93 isolated checks plus combined run.|Merge, -m 1 69d9473b53|
|ea765bf1a9|Match lane usage and paid readers.|109 final agent tests plus combined run.|Merge, -m 1 ea765bf1a9|
|a920cad87c|Compare typed and compact repairs locally.|Calibrated local trials on two model sizes.|a920cad87c after 7caee5b0a9|
|85141eb927|Persist command arrays and invalidate metadata caches.|Round-trip, evidence and version tests.|85141eb927 after 0fdb4126e3. Retain decoder for new state as in DECISIONS.md|
|0fdb4126e3|Offer safe command lookups to builders.|Malformed, long and sensitive command tests.|0fdb4126e3|
|7caee5b0a9|Require wider checks for positive local scores.|Pinned references and 135 maintenance tests.|7caee5b0a9|
|fd95a2a107|Match cache reuse to home inputs and Git discovery.|364 tests. Prior 843f66ee09 canceled by f4be4b50c6.|fd95a2a107 only, then check without cache|
|e14a25df74|Bound merge history checks and handle UTC stamps.|103 tests and the same 32 candidates.|e14a25df74|
|fd50b34078|Bound prompt reads for overdue records.|53 tests and identical prompt hashes.|fd50b34078 after 82a24197ec|
|82a24197ec|Recheck conflict evidence against the current record and HEAD.|65 tests including two race cases.|82a24197ec|
|247caa0b22|Bound trigger filings and retry deferred work.|Budget, repeat and recurrence tests.|Merge, -m 1 247caa0b22|
|f4faf3cb96|Suppress duplicate missing-branch warnings and refuse bad drafts.|Restoration and close checks plus combined integration.|Merge, -m 1 f4faf3cb96|
|990938bc7f|Restrict conflict scope to the candidate and recheck under lock.|141 tests, including stacked changes.|990938bc7f|
|cb451346a0|Tie held verdicts to exact records, command and environment.|93 tests, three stale releases eliminated.|cb451346a0|
|6fbc4a1276|Recognize available CLI alternatives to missing modules.|T-5917 import and command cases.|6fbc4a1276|
|082b52ee18|Integrate T-8296, update the T-8162 caller and retain existing lint coverage.|58 tests with invocation checks.|Merge, -m 1 082b52ee18|
|5e1dc00dd9|Limit worker bookings, prevent overlapping planning and tolerate broken recovery timestamps.|Two bookings for two slots and six malformed cases.|Merge, -m 1 5e1dc00dd9|
|0504f056fa|Share archive reads, bound repeated pairs and show the relevant recurring fix.|One scan per four adoptions, 61 pairs to eight.|Merge, -m 1 0504f056fa|
|f0564b8d19|Record a read-only home metadata lookup.|21 checks.|f0564b8d19|
|ea77bfe5b7|Separate lock waits from lasting refusals.|71 checks, one genuine lock hold removed.|ea77bfe5b7|
|7dc399ba0f|Derive the alert cache from project state.|17 checks, unchanged inventory limit.|7dc399ba0f|
|f5ef8f10fe|Skip held resumes and retain redacted recovery logs.|One wasted resume removed and five job log paths tested.|Merge, -m 1 f5ef8f10fe|
|478faa8cf8|Bound lesson follow-ups, check provenance and require useful incident evidence.|Four failure cases, expired rules and filing limits.|Merge, -m 1 478faa8cf8|
|803fbc86c4|Wake on an aging, unhandled concern.|Quiet tick and expiry checks.|Merge, -m 1 803fbc86c4|
|d0e607ea69|Exercise local planner handoff without an installed assistant CLI.|Stubbed local run.|Merge, -m 1 d0e607ea69|
|9d0bd75b00|Share one retry budget across history paths.|Ten possible attempts reduced to five.|Merge, -m 1 9d0bd75b00|
|c6e7454590|Require current evidence for every executable criterion.|176 tests including stale checks and direct completion.|c6e7454590|
|3bd9e1f5d7|Plan eligible unscoped work earlier.|One eligible head recovered.|Merge, -m 1 3bd9e1f5d7|
|a01fabff99|Rediscover late work with available capacity.|Two of two lanes retained.|Merge, -m 1 a01fabff99|
|58bf6109cc|Require exact preview provenance for human fix adoption.|Changed records and machine flows checked.|Merge, -m 1 58bf6109cc|
|c17344a925|Batch temporary index removals.|115 tests and two identical proof trees.|c17344a925|
|e9bb319a3a|Limit worker hints to trusted, exact command pairs.|At most three pairs, 293 combined tests.|Merge, -m 1 e9bb319a3a|
|21121e02e2|Answer whole status requests locally and explain waits.|Zero model calls, one bounded wake row.|Merge, -m 1 21121e02e2|
|7c8c0f58a7|Order captures numerically, reduce empty planning, contain notification errors and avoid repeat reads.|264 combined tests.|Merge, -m 1 7c8c0f58a7|
|0042cdfdd8|Reconcile three native pins and hold child spawns during low memory or high load.|41 postcommit checks plus native equivalence.|Merge, -m 1 0042cdfdd8|
|a92dab78c9|Fail missing measured context layers.|33 tests.|Merge, -m 1 a92dab78c9|
|cb6ec35c5f|Treat zero as clearing the full-gate override.|Four cases and pending live verification.|cb6ec35c5f|
|daad407b57|Detect missing secondary runner coverage.|13 tests.|daad407b57|
|e853419e38|Recover final plans through ordinary validation and allow one unmetered correction.|134 tests including copied example refusal.|Merge, -m 1 e853419e38|
|b9042e35a4|Check available modules on the reviewed tip.|13 tests without importing proposed code.|Merge, -m 1 b9042e35a4|
|f2a284ef1f|Bound lesson reviews within the shared budget.|48 checks, at most one per day.|Merge, -m 1 f2a284ef1f|
|f40db77e47|Separate runner names and report rejected selections.|11 checks.|f40db77e47|
|45e9861820|Explain pilot ownership and ignore duplicate attempts for settlement.|20 checks.|Merge, -m 1 45e9861820|
|7a75d5e9e3|Use one ownership snapshot for late findings.|27 checks, two reads to one.|Merge, -m 1 7a75d5e9e3|
|b121d02e7b|Handle wrapped and annotated imports.|21 tests and 92 malformed records to zero.|b121d02e7b|
|c38388b0fb|Fill a plan only in a proven idle checkout.|133 joint tests.|Merge, -m 1 c38388b0fb|
|45ca5ff796|Compute source stems once per build.|38 tests and ordered-link equality.|45ca5ff796|
|46aa6e6ac0|Avoid whole retries after slow failures and keep both quick failures.|Five targeted cases and combined suite.|46aa6e6ac0|
|d89878cfd2|Reject circular criteria and retain checks on prerequisite tasks.|52 tests after ID scoping.|Merge, -m 1 d89878cfd2|
|25582b2341|Count interrupted sessions once.|Ten checks including an unavailable second executable.|Merge, -m 1 25582b2341|
|14f39e8660|Assert attribution on rival fallback.|Twelve deadline cases.|14f39e8660|
|a4844a6451|List the bounded repair draw.|17 prompt inventory tests.|a4844a6451|
|4c857b25fe|Check both a short ID and the exact record under moved state.|41 tests.|4c857b25fe|
|9e52c873ea|Reuse identical nodes for the second census traversal.|47 tests and identical full scan hash.|9e52c873ea|
|df9a33b95e|Expose a bounded read-only handoff.|48 postcommit checks.|Merge, -m 1 df9a33b95e|
|e6df0dd799|Name the owner of a refusal.|35 tests and six postcommit checks.|Merge, -m 1 e6df0dd799|
|e27bc1e164|Write an unblock or drop with its decision under one lock.|20 tests. A process crash between file writes still needs reconciliation.|Merge, -m 1 e27bc1e164|
|94787d7c08|Add opt-in spending and launch caps per task.|59 tests and 192 combined. Disable with budget set --task-off and a reason.|Merge, -m 1 94787d7c08|
|1fa2a66176|T-13988 recognize wrapped unavailable Python verifiers.|79 checks including nested wrappers.|Merge, -m 1 1fa2a66176|
|e39586cb23|T-8620 refresh review recency on reuse without extending expiry.|Five reviewer calls fell to four.|Merge, -m 1 e39586cb23|
|5038f1d0a5|T-10438 group review exceptions by normalized signature.|69 checks. No raw exception text in the signature.|Merge, -m 1 5038f1d0a5|
|fd37aa7a8b|T-14376 exclude home from project discovery, protect home mirrors.|Two red cases repaired, 35 passed.|Merge, -m 1 fd37aa7a8b|
|cae2f97150|T-12271 parse adjacent input redirects in draft checks.|Eight failing subcases repaired, 22 passed.|Merge, -m 1 cae2f97150|
|9fd7797512|T-14364 identify the host behind lane refusals.|11 checks.|Merge, -m 1 9fd7797512|
|4e9786e05b|T-9219 retain one interruption marker on repeated session end.|31 combined and eight parity checks.|Merge, -m 1 4e9786e05b|
|5b31cc91af|T-12271 exclude redirected example inputs from step targets.|14 checks.|5b31cc91af|
|9f111277ce|T-9858 hold new starts during failed recovery and recheck cost.|89 checks, then 236 combined.|Merge, -m 1 9f111277ce|
|a8fe91ea5d|T-8285 compact literal reads and preserve shell quoting.|46 checks.|Merge, -m 1 a8fe91ea5d|
|3f1385c1f6|T-5841 deduplicate wrapper reports of the same miss.|Four reports become two actual misses.|3f1385c1f6|
|47a831749d|T-12271 suggest an available CLI for isolated interpreter misses.|13 checks.|47a831749d|
|d8b34c253b|T-10737 reuse unchanged document scans and update rule extraction.|Check content invalidation and rule index.|Merge, -m 1 d8b34c253b|
|75a76257b1|T-13825 bound wait for a job, file or process to 570 s.|86 combined checks.|Merge, -m 1 75a76257b1|
|be9e2bd4b6|T-10453 isolate compact shadow test writes.|16 passed. No writes reached the outer state.|be9e2bd4b6|
|803beb015c|T-14453 classify spawn parity fixture overrides.|21 focused and 129 combined passed.|803beb015c|
|2fb67471a8|T-14454 refuse ambiguous resets, name remedies and skip equal sets.|220 combined passed including the next change.|Merge, -m 1 2fb67471a8|
|46ade68f02|T-6961 and T-12481 keep dated findings and recover delayed measurements.|Verify ownership, one replay and no lost measurement.|Merge, -m 1 46ade68f02|
|ba2df95b2e|T-14043 scope six Smith subprocess modules.|Six selection tests, 117 scenario tests and rebuilt map.|ba2df95b2e|
|ce4e0f1db4|T-8608 bound unassigned reviews and retain clipping information.|Three focused checks, including 40 findings and a long field.|ce4e0f1db4|
|a38ff37bbb|T-6533 restore URI checks on headless reads.|Ten scope checks.|Merge, -m 1 a38ff37bbb|
|ec7b6f4bcc|T-12481 require current passing host evidence.|155 combined checks.|Merge, -m 1 ec7b6f4bcc|
|da3c3b5090|T-4379 match learned fixes to the program and error.|Three red cases repaired, 50 checks passed.|Merge, -m 1 da3c3b5090|
|1ca03e4982|Respect a live worker token even on a missing lane.|103 with T-9646.|Merge, -m 1 1ca03e4982|
|ddb1f60ad9|Show up to 12 current train failures once, bounded to 500 events.|Recovery brief cases.|Merge, -m 1 ddb1f60ad9|
|8bbc842399|Stop creating fixture classes during discovery.|61 checks.|8bbc842399|
|3b8b6b25f6|Exercise the actual T-11985 stale-tree refusal with a second required command.|6 checks.|3b8b6b25f6|
|65c58dcc84|Restore hidden checklist tests.|9 checks.|65c58dcc84|
|9856e76ed2|Reject shadowed test definitions and count live methods only.|6 checks, 32,144 visible methods at that revision.|9856e76ed2|
|b717294499|Narrow proven local imports and preserve fixture dependencies.|162 checks including the nine earlier failures.|b717294499|
|d58e49f181|Review old captures once in a local report.|16 recorded, zero repeat writes.|Merge, -m 1 d58e49f181|
|02a01f2de3|Distinguish incomplete suites and cap the load multiplier.|Explicit limits unchanged, default bounded to 14,400 s.|Merge, -m 1 02a01f2de3|
|fb8df3cc71|Group compatible untouched captures with distinct checks.|Four requests to two groups, 192 combined checks.|Merge, -m 1 fb8df3cc71|
|5299020864|Exclude prose after the closing command delimiter.|242 checks including T-10504, T-10732 and T-7570.|5299020864|
|71f724ae65|Compile the folded header pattern only on use.|17 combined checks.|71f724ae65|
|ef33234ba3|Use temporary configuration for the preview regression.|17 combined checks.|ef33234ba3|
|22ae4351ac|Align demo station history with live rendering.|17 combined checks.|22ae4351ac|
|18b44ca597|Require readable memory telemetry to select native launch.|Two native runs, each 52 passed and two skipped.|18b44ca597|
|fccbc4b762|Guard deferred proof publication, quick merges and reverts.|Reproduced sibling edit and forced recheck, 167 combined checks.|Merge, -m 1 fccbc4b762|
|585f63c726|Recheck capture and prediction ownership and report saved plans accurately.|Two saved despite a mirror failure, zero on real rollback.|Merge, -m 1 585f63c726|
|bb9e4c6f8b|Verify explicit step assignments.|Three false positives fixed.|Merge, -m 1 bb9e4c6f8b|
|9457b38938|Group ordered log appends, classify before clipping.|25 saves to one.|9457b38938|
|c531001e0e|Preserve the destination class on capped intake.|16 focused and 156 combined checks.|c531001e0e|
|a5472e6072|Measure delivery scope from the actual rebase range.|29 focused checks.|Merge, -m 1 a5472e6072|
|b2166f8fa2|Test acceptance diagnostics and distinct reviewer findings.|Three exact selectors plus eight recovered checks together.|Merge, -m 1 b2166f8fa2|
|13901427d6|Detect the missing plugin test binary before the Python suite.|Zero attempts when missing, 102 checks.|13901427d6|
|551b751ebb|Suppress repeated age-only park writes.|Replay and 155 combined checks.|551b751ebb|
|a3b42155a3|Share exact queue tests for diagnosis.|143 maintenance tests and a three-request trial.|a3b42155a3|
|7734115832|Keep per-member criteria, reject late gaps and stale planner inputs.|Four failing regressions corrected.|Merge, -m 1 7734115832|
|b5f15f2e80|Expose pipeline warnings in steward stall.|200 combined checks, 20 ledger windows.|b5f15f2e80|
|ab3f247ecd|Merge T-5007 child waves onto a checked parent ref. Keep children out of all trunk shortcuts.|28 targeted, 45 and 47 in broader runs.|Merge, -m 1 ab3f247ecd|
|fb1067c91b|Retain live claims and clear dead owners only. Cover worker exit under contention.|133 combined. Reverted private copy exposed the regression.|Merge, -m 1 fb1067c91b|
|52b208e3f4|Create just the speculative plan using a full parent index.|Three paired worktrees. Median 872 to 32 ms rounded.|52b208e3f4|
|bde36e51a2|Require an exclusive plan path and successful one-file commit before publication.|Stage errors remain unadoptable. Combined 74 tests.|bde36e51a2|
|841257cc73|Close draft prediction and plan fixture handles.|74 combined tests.|841257cc73|
|759b92360c|Require explicit blocker reasons, limit board output and hold an unreadable worker return.|46, 12 and 27 targeted checks.|Merge, -m 1 759b92360c|
|eebeee71e1|Add fresh parent close checks, reject interrupted hunk evidence, retain inconclusive stale selections.|13 big-close, 31 and five hunk checks plus three task cases.|Merge, -m 1 eebeee71e1|
|ef84c0a186|Preserve the first startup card and restore missing per-lane ignored briefs.|335 combined checks.|Merge, -m 1 ef84c0a186|
|a07c0ac433|Register the final planner envelope reader and reject earlier successes followed by other data.|14 targeted, 130 combined.|a07c0ac433|
|8630e10d93|Share positive resource setting parsing. Recheck native mirror source pins.|SampoEnvNames and SpawnAdmission with the actual native binary.|8630e10d93|
|d2852b5627|Match homes for reusable CLI evidence. Require a fresh check when the home changes.|Nine repeats and 335 combined checks.|d2852b5627|
|16b45a4c27|Merge T-8453, restore historical coverage and require independent landing data for T-8198.|123 checks and a 4,129-task snapshot comparison.|Merge, -m 1 16b45a4c27|
|40065e243f|Check each raw ledger link and isolate native fixture bytecode effects.|Native batch with 89 passes and three skips after the shared fixture fix.|40065e243f|
|d843dceca8|Merge T-3913 with one bounded admission window.|161 worker and runner tests, 130 combined.|Merge, -m 1 d843dceca8|
|4fff2cc06c|Charge truncated Smith replies, reject partial actions and serialize final train audit reads.|29 Smith cases, 29 publication checks and two stressed 21-lane passes.|Merge, -m 1 4fff2cc06c|
|e4136b9a75|Use a real lock directory in both conflict tests.|Two errors before. Six conflict cases pass.|e4136b9a75|
|b0801efc1f|Name the number of omitted failing classes in hunk diagnostics.|Three of eleven omissions disclosed. LeftOut and InterruptedBaseline pass.|b0801efc1f|
|7d19feafb3|Serialize marker file binding and reclamation for concurrent checkouts.|Twelve-worker reproduction, native suite and restore test pass.|7d19feafb3|
|926dd86e5f|Discover main queue and inbox in one pass. Report missing and partial criteria.|Nine diagnostic tests and exact equality on all 1,499 entries.|926dd86e5f|
|7c5bf649cb|Merge T-14439 guarded conflict isolation, inherited failure evidence and culprit reporting.|189 before merge, 71 postcommit PM tests and 266 combined.|Merge, -m 1 7c5bf649cb|
|3bbd46afd9|T-13502 permit explicit first-parent credit on eligible trunk commits.|83 targeted checks, 20 postcommit and 266 combined.|Merge, -m 1 3bbd46afd9|
|6ef2972282|Normalize an unambiguous Smith plan label.|15 plan checks.|6ef2972282|
|08e480fc1a|Pick reasoning from paired local history only when allowed.|126 thinking and plan checks.|08e480fc1a|
|b79d1a2cc3|Require a review finding near the named symbol.|22 review checks.|b79d1a2cc3|
|1e543f260f|Use remaining opted-in search on a failed earlier edit.|62 search checks.|1e543f260f|
|bf525c94b2|Honor model exclusions before cache access or paid fallback.|239 model checks and 31 follow-ups.|bf525c94b2|
|baf4ffa960|Recover T-8288 launch receipts and lane checks.|35 lane and environment checks, 39 evidence checks.|Merge, -m 1 baf4ffa960|
|d150cdef49|Integrate T-6666 and protect local card updates.|194 checks on the exact prospective tree.|Merge, -m 1 d150cdef49|
|5dbac537f3|Report incomplete control ledger appends.|52 control checks and 63 combined.|Merge, -m 1 5dbac537f3|
|6e5de97d8d|Recover eligible parked lanes, clean handbacks and one queue writer.|46 queue checks and 284 combined.|Merge, -m 1 6e5de97d8d|
|357ed74b04|Preserve model job through reasoning extras and planner accounting.|387 model and search checks.|357ed74b04|
|7a24d257c2|Share the exact record or console failure reader.|25 release and train checks.|7a24d257c2|
|3abe0f2280|Identify an affected failure after an interrupted first attempt.|58 release checks.|3abe0f2280|
|280e80a593|Keep per-run exception detail in train diagnostics.|43 train checks.|280e80a593|
|fbb3d83857|Log train start and express members, including empty trains.|81 timing and measurement checks.|fbb3d83857|
|3e496a46b8|Consume priority on a successful serial or pooled launch.|26 queue and 14 postcommit checks.|Merge, -m 1 3e496a46b8|
|cde8442a00|Recover interrupted pin history and require exact promotion evidence.|162 control and watchdog checks.|Confirm no pending append first, then -m 1 cde8442a00|
|2e462df98a|Recover four groups of lead and CLI regression cases.|13 checks.|2e462df98a|
|47dd78b89f|Flag an absent run.py module before dispatch.|49 checks and 361 confirmed missing requests.|47dd78b89f|
|8338e96dc5|Explain a filter that selects an entire module.|16 checks.|8338e96dc5|
|5a7da456ee|Require evidence flags to be classified explicitly.|EvidenceFlagsTripwire.|5a7da456ee|
|ce6dcfacae|Keep manual check instructions outside executable verification.|43 criteria and CLI checks.|ce6dcfacae|
|6ee4a5d822|Show truncation of long train exceptions.|17 reader and presentation checks.|6ee4a5d822|
|77f526585c|Exclusive GPU measurement turn.|Lease and contention tests.|77f526585c|
|e552321ada|Loopback-only serving measurements.|Fake servers and two installed models.|e552321ada|
|861afd2ff1|Held-out recommendation with speed floor.|test_smaller_pick.|861afd2ff1|
|0abb5959ff|Pilot refusal identity and watchdog deduplication.|test_pilot, PilotRepeat and CloseRefused.|Merge, -m 1 0abb5959ff|
|dfefd91177|Pin the quantization server, source and catalog updates.|test_models_quant and test_modelcard.|dfefd91177|
|cf8fe6a850|Bound the paired compression walk.|test_smaller_squeeze.|cf8fe6a850|
|60ffcaee5d|Opt-in common-scope dispatch and proof-aware session reuse.|test_run_batch and 69 combined checks.|Merge, -m 1 60ffcaee5d|
|8abfa77224|Match common cases and store measurements outside the checkout.|31 focused tests.|8abfa77224|
|2ee34fe385|Time-boxed report, note and prompt inventory.|217 combined tests after correction.|2ee34fe385|
|fb462322f5|Preserve survivor edits and measure historical costs.|Batch drop, scope drift and cost fixtures.|Merge, -m 1 fb462322f5|
|1bcc38ab0c|Daily steering and concern-hold measurements.|143 tests on the agent branch and 194 combined.|Merge, -m 1 1bcc38ab0c|
|d9b8aaa663|Detect exact historical changes by file transition and order.|15 lane review tests. The ten subsequent history-only merges are listed in docs/LANE_REVIEW.md.|d9b8aaa663|
|404179c297|Reuse active briefs for stall checks.|test_stalled_work and test_steward_stall.|Merge, -m 1 404179c297|
|df342c1881|Map the live task, preserve totals and show failures during reruns.|41 Python checks plus isolated renderer checks.|Merge, -m 1 df342c1881|
|80a1eb802d|Warn on older lane-only state paths.|test_evidence and BoardPosture.|80a1eb802d|
|78d9057e6c|Normalize base test invocation before its run ID.|BaseCheckNormalize and first-failure tests.|78d9057e6c|
|de5b6b23d1|Keep launcher overrides out of checks.|OperatorSwitches, deadline, slot and 71 combined checks.|de5b6b23d1|
|b842771737|Reserve explicitly enabled disk recovery safely.|test_disk_repair, disk pressure and damaged-state fixtures.|Merge, -m 1 b842771737|
|e4451df6a9|Require a protected failing planner test for the optional scalar-case path.|test_smith_planned_tests and ExamArm.|Merge, -m 1 e4451df6a9|
|2d7c02c3c4|Separate relaunch silence and temporarily missing activity.|56 focused and 24 postcommit checks.|Merge, -m 1 2d7c02c3c4|
|27655f4bf8|Bound outlines and substitute one verified result when enabled.|test_card_substitution and OutlineCap.|Merge, -m 1 27655f4bf8|
|2ea21485e4|Derive resolver test prefixes from recognized project runners.|ProjectTestPattern, HeadlessEdit, ConflictEdit and Lean.|2ea21485e4|
|ac051c9985|Compare observed serial search prefixes without extra draws.|test_best_of_n and planned-test integration.|Merge, -m 1 ac051c9985|
|a4a87695e6|Remove the optional cleanup grant before tests.|EnvClassified and 702 combined checks.|a4a87695e6|
|3a4f10fec0|T-5100 Match affected tests to parser verb segments and retain shared edits.|test_parser_segments|3a4f10fec0|
|c5d43559c1|T-5230 Show measured evidence wait times and actionable overdue checks without disrupting polling.|test_task_wait_typical|c5d43559c1|
|b4fe91174e|T-5228 Exclude failed trains, nonzero evidence and invalid durations from wait medians.|test_typical|b4fe91174e|
|7652fc545f|T-5106 Measure hook CPU and rotate async samples outside the event feed.|test_hook_cpu_rows|7652fc545f|
|c856771e08|T-5131 Rank compatible profiles by held-out scores and record the requested job.|test_modelcard and test_purpose_route|c856771e08|
|f5e8067983|T-5108 Correlate outer CLI CPU and child work without logging arguments.|test_verb_cpu_rows|f5e8067983|
|cbd8836797|T-5101 Narrow lane map links only on complete current function evidence and matching runner digests.|test_affected_narrow_links|cbd8836797|
|7ac23ffbe6|T-5109 Sample CPU of both status lines without changing their output.|test_status_cpu_rows|7ac23ffbe6|
|3a8e31ec59|T-5229 Wake on measured job overruns within the hard deadline and show one recovery.|test_job_overrun_wake and test_wait_typical|3a8e31ec59|
|7fbe39270b|T-5135 Name completion jobs and route screened local pools before probing.|test_purpose_named and test_purpose_text_jobs|7fbe39270b|
|688fc4aac9|T-5111 Decode post-tool payloads once across typing, posture and dispatch.|test_post_lean|688fc4aac9|
|d20bdb5ced|T-5107 Attribute process starts to test classes and record correlated run costs.|test_run_spawns|d20bdb5ced|
|2e57080bd3|Preserve CPU gate thresholds after Sampo normalizes the environment.|test_run_cpu|2e57080bd3|
|591dcecb01|T-5141 Pin a local code actor and separate reasoning slots without enabling planner powers.|test_smith_purpose|591dcecb01|
|ba7c6ce535|T-5106 Measure process CPU in native hook rows and verify telemetry parity.|test_fast_equiv and test_post_lean|ba7c6ce535|
|4fd47c5d57|T-5113 Forecast CPU by surface from observed work and exclude nested charges.|test_cpu_forecast|4fd47c5d57|
|f14bca34b5|T-5226 Arm idle sessions on live lane and foreground call deadlines with once-only recoveries.|test_builder_wake and test_wake_builders|f14bca34b5|
|15066b520a|T-5115 Expose a ranked CPU forecast with enforceable bounds and coverage.|test_cpu_forecast_cli|15066b520a|
|c29d4b0fa0|T-5118 Reject malformed Git answers and keep index and reflog queries fresh.|test_git_kept|c29d4b0fa0|
|5cb2efab6b|T-5116 Measure machine percentage at 100 agents and fail on absent activity.|test_measure_cpu|5cb2efab6b|
|d5a679e281|T-5139 Keep both arms of code benchmarks on compatible profiles and cover hook routing.|test_bench_tbench and test_purpose_hook_jobs|d5a679e281|
|c887174233|T-5227 Notice same-second dependency closes on the next sweep without replaying old blocks.|test_stop_sweep_unblock|c887174233|
|b5fcde8c16|T-4320 Exercise mixed stall recovery and per-command task wait output end to end.|test_stall_noticed and test_task_wait_elapsed|b5fcde8c16|
|ee6626f0e2|T-5112 Reject repeat process explosions in the train and charge both attempts.|test_run_spawn_gate|ee6626f0e2|
|265ec56951|T-3832 Keep card drafting, proposals and nightly local jobs on compatible profiles.|test_purpose_named|265ec56951|
|076a8098fe|Count command construction in the Claude gate inventory without treating a prefix comparison as a launch.|test_claude_gate|076a8098fe|
|85e3f70ef3|T-3832 Prevent job exclusions from escalating structured decisions to cloud.|test_purpose_route|85e3f70ef3|
|5f0fe1ab70|T-5229 Recover measured waits from redacted shell start records in one history pass.|test_job_overrun_wake and test_wait_typical|5f0fe1ab70|
|3d10083270|T-3750 Reject wrong specialists for exam stages and embeddings.|test_louhi_pipeline and test_purpose_route|3d10083270|
|73fd8c79de|Prevent benchmark children from inheriting live state, session and background overrides.|test_bench_hooks|73fd8c79de|
|7a51d9e13a|T-5120 Reuse local steward features for abstaining classifiers and chronological held-out checks.|test_steward_head|7a51d9e13a|
|f5d5bf36ed|T-5114 Gate hook CPU medians against bare Python in two isolated windows.|test_hook_cpu_budgets|f5d5bf36ed|
|edca487b63|T-5117 Link forecast overages to measured launcher costs and explicitly estimated native candidates.|test_rust_candidates|edca487b63|
|43136d614b|T-5102 Keep first linked and sentinel failure details before the flake retry.|test_close_first_failure|43136d614b|
|a902d25a28|Include lane-held and batched work in an explicit read-only open-brief diagnostic.|test_sampo_queue_checks|a902d25a28|
|52b6f14387|T-5104 Save the lane merge under review before train bisection changes HEAD.|test_lane_train|52b6f14387|
|4e90960234|T-5123 Allow only winning, opted-in steward lenses to add to the audit review floor.|test_steward_gate|4e90960234|
|d1d170b4f3|T-5118 Verify ref reuse and invalidation across sessions, prompt handling and the pane.|test_git_kept_hooks|d1d170b4f3|
|5a564e5170|T-5120 T-5123 Index the steward head and gate in the required module map.|test_rules_index.PathRules|5a564e5170|
|460d959f14|T-5136 Verify cards with independent confined generators before preferring proven matches.|test_carddiff and test_prompt_site_inventory|460d959f14|
|52ada2a3db|T-5104 Replay affected selection at recorded red merges and flag missing evidence.|test_select_backtest|52ada2a3db|
|3988d1f672|T-5143 Pair graded cards-on trials with project and run matched reference outcomes.|test_cardgap|3988d1f672|
|06d29b255d|Classify isolated card trials and local model writes without raising the privacy ceiling.|test_private_sink_inventory|06d29b255d|
|dc2041b6f5|T-5145 Restrict held bench to graded references and expose worst paired cards gap.|test_cardgap|dc2041b6f5|
|fd7bde46ef|Keep overlapping test costs during pruning and preserve unreadable history.|test_run_spawns|fd7bde46ef|
|9c13a0629f|T-5248 Report each live model use and its deciding exam in doctor.|test_doctor and test_placebench_live|9c13a0629f|
|c70ddd3f28|Bootstrap the CPU forecast fixture when selected in a fresh test worker.|test_cpu_forecast|c70ddd3f28|
|fa6fc7bfc3|T-5140 require parent works verdicts on both staged SVGs before applying bundled post cards.|test_card_render|fa6fc7bfc3|
|7b7782be5e|T-5248 Grade recorded placement decisions for explicit exam adoption.|test_placebench_live|7b7782be5e|
|6fab9fad1c|T-5142 draw and source-check bundled art in confinement and render both palettes in the parent.|test_art_card_pair and test_callcards|6fab9fad1c|
|ef3349d693|T-5125 Retrain all local steward heads after verified closes under one bounded background lease.|test_steward_retrain|ef3349d693|
|81be299be0|T-5208 Bound second opinions and compare last votes with proved task outcomes.|test_council|81be299be0|
|64cda3ddb7|T-5144 Require matching held-out search wins before spending spare local turns.|test_vsearch_trigger|64cda3ddb7|
|c64938b7d9|T-5211 link project hand-offs to exact bus receipts and report real closes once.|test_handover|c64938b7d9|
|dd8cf0be4e|Restore the smaller model report and model-tags card to command and harness inventories.|test_site_features and test_harness_parity|dd8cf0be4e|
|f055cec9a9|T-5214 Report council checks, splits and proved reviewer records in the CLI.|test_council|f055cec9a9|
|3ff6ff8c87|T-5213 prioritize eligible run hand-offs and acknowledge only successful worker launches.|test_handover_run|3ff6ff8c87|
|4a565fae68|T-5208 Classify literal command risks using the guard parser and publish rules.|test_council_risk|4a565fae68|
|307fdcaa05|T-5209 Review plans and proof-checked completion claims on independent local profiles.|test_code and test_council_smith|307fdcaa05|
|d42290ba77|T-5125 Isolate training switches and verify the pinned intake write destination.|test_run.EnvClassified and test_private_sink_inventory|d42290ba77|
|f45c2792f7|T-5211 persist hand intent before mail and recover interrupted project replies.|test_handover|f45c2792f7|
|0299ee079d|T-5211 Register hand-offs in the CLI index, feature pages and compatibility table.|test_showcase and test_harness_parity|0299ee079d|
|da14e0b8ca|T-5210 Require an independent checker on risky model actions after the guard passes.|test_council_steps|da14e0b8ca|
|3551f324ad|T-5212 Deliver task mail to active agents and acknowledge only complete local Smith turns.|test_bus_agents|3551f324ad|
|98974e67f0|Measure first votes and final council decisions on paired local Sampo proposals.|test_sampo_council_eval|98974e67f0|
|38db91258f|T-5212 Derive each receipt directly from the state directory and verify its scope.|test_private_sink_inventory|38db91258f|
|e12c2316de|Defer optional reviews under host memory pressure without triggering a replan.|test_council_smith|e12c2316de|
|b6c7f873da|Ask reviewers for a concrete comparison and retain matched local results.|test_sampo_council_eval and test_council_smith|b6c7f873da|
|1235f281eb|T-5259 Resolve short task IDs, bare match and fresh usage conditions in deferred work.|test_defer_conditions|1235f281eb|
|e02c76627b|T-5242 Guide each GIANT milestone by its own wave without waiting on its children.|test_big_giant_wave|e02c76627b|
|d9488016d2|T-5252 validate bulk fold verdicts together and exclude placed work from standalone counts.|test_fold_cli|d9488016d2|
|21a4d5274e|T-5261 Share deferral parsing and seven-day limit between task block and defer.|test_blocked_review and test_defer_conditions|21a4d5274e|
|60de5f7896|T-5253 import reader proposals and promote selected drafts through locked fold validation.|test_fold_propose|60de5f7896|
|0c84a43704|T-5256 draft unplaced fold items from cited completions, duplicate scores and milestone overlap.|test_fold_propose|0c84a43704|
|f37cc306e5|T-5243 Land GIANT milestones against the build through all close stages and fast-forward the programme safely.|test_big_milestone_close|f37cc306e5|
|cb4bddd7b4|T-5263 Revive due work hourly and expose deferred review, list and check.|test_defer_review|cb4bddd7b4|
|70948d3b5c|T-11532 refuse guarded calls when both task readers fail.|test_hook_fallback_safety|70948d3b5c|
|ac558c02be|Require all configured checks on the selected release tree before reusing a pass (T-5087).|test_ship_behind_pass|ac558c02be|
|ba2fb226c0|T-11532 pin the existing committed hook library to one HEAD across lazy imports.|test_hook_fallback_safety|ba2fb226c0|
|16b4f7eac7|Notify sessions on the running Sampo checkout before scheduling closes (T-5198).|test_reach_land|16b4f7eac7|
|03a3dabc04|T-5264 Give legacy deferrals bounded, cached condition review without automatic drops.|test_defer_read|03a3dabc04|
|8985bf050f|T-5088 refuse task completion when its evidence gate cannot load or raises.|test_hook_fallback_safety|8985bf050f|
|df1acf97a9|T-5244 Close GIANT programmes once on proven milestone merges without another landing.|test_big_giant_close|df1acf97a9|
|16bbfe654b|T-5202 Measure successful merge delivery times and fail bounds on recorded misses.|test_measure_reach|16bbfe654b|
|e22dba2057|T-5260 Report the percentage of mature user captures closed within seven days.|test_measure_week|e22dba2057|
|1630a8bbaa|T-5200 Fast-forward the installed branch from an explicit local ref and report reach after updates.|test_update_from|1630a8bbaa|
|f810fdd801|Track the relocated trunk-red dispatcher and cache exclusion in the failure audit.|test_train|f810fdd801|
|fecf743ea3|T-3505 T-3842 Pin busy-store skips between actual timeout failures.|test_night|fecf743ea3|
|86ac069df8|T-5201 deploy landed Sampo heads to explicitly bound boxes with one bounded worker.|test_reach_boxes|86ac069df8|
|cb1cb359c5|T-7195 Bound lock retries across pool writes and prevent duplicate resume mutations.|test_core_lock_default|cb1cb359c5|
|0d0c191629|Distinguish unreadable Git ancestry from work left off trunk.|test_pm_reopen.AncestorExitCodes|0d0c191629|
|8b8756099b|Recover T-5083 and verify omitted checks once per merged batch before granting credit.|test_big_close and test_lane_train|8b8756099b|
|54c1be3061|Distinguish GIANT ancestry probe failures from a divergent branch.|test_pm_reopen.AncestorExitCodes and test_big_giant_close|54c1be3061|
|0879fc32f3|Never follow a symbolic smoke marker into a branch when recording proof.|test_greenref|0879fc32f3|
|dd09bcd986|Run staged live interaction checks once per affected set and preserve lane reach (T-5090).|test_train_live|dd09bcd986|
|08f2802505|Keep omitted checks and urgent failure capture on the quick landing path.|test_fastmerge|08f2802505|
|2c4ca249cd|T-7061 Preserve the restart limit and actual remedy result when the ledger fails.|test_sentinel|2c4ca249cd|
|3251ca84ca|T-7061 Preview and safely disable owned sentinel watchers before uninstalling their runners.|test_sentinel and test_uninstall_run_units|3251ca84ca|
|28d737cf89|T-5254 Apply accepted fold verdicts with a guarded target-first move and resumable drops.|test_fold_apply|28d737cf89|
|45063c3091|Run the other configured ship checks even with an explicit suite and record only full passes.|test_run and test_ship_behind_pass|45063c3091|
|5590db3894|T-5154 Project nine board parts into bounded, redacted kit panels.|test_panel_feed|5590db3894|
|503b090aa5|T-13534 Guard fallback space and inodes, skip rebuildable bulk and stage copies privately.|test_core|503b090aa5|
|cb3ac785e3|T-5156 Cover bigs, asks, sessions, ship, usage and guard in Board order.|test_panel_feed|cb3ac785e3|
|c7123240cf|Check a unique failing test directly against its parent before skipping bisection (T-5086).|test_pm_trace_reach|c7123240cf|
|09a23a3570|Register the deferred work commands with the task-management harness family.|test_harness_parity|09a23a3570|
|3b26a66ee5|T-5257 Apply milestone joins via guarded big fold and adopt, preserving lane work and criteria.|test_fold_apply|3b26a66ee5|
|4cdbc7f391|T-5157 Render the live Board in SVG, HTML, terminal and bounded cell frames.|test_panels_live|4cdbc7f391|
|6ff5211914|T-5255 Measure standalone, unclassified and independently checked fold work in tasks.|test_measure_fold|6ff5211914|
|da264708c9|T-2746 Limit direct home and plugin migrations in agent sessions to dry runs.|test_migrate|da264708c9|
|c6095ac506|T-5085 Recover damaged hook imports only from the privately recorded smoked parent.|test_hook_green_fallback|c6095ac506|
|7d7562ba0c|T-5158 Check SVG labels and content across the panel rendering matrix.|test_panel_qa|7d7562ba0c|
|1079a2578e|T-5249 Classify before duplicate routing and tier intake items outside the write lock.|test_capture_classified|1079a2578e|
|f06f3ca47b|T-5160 Fix label collisions and maintain contrast through all kit motion phases.|test_panel_qa|f06f3ca47b|
|b2928a6365|T-5091 Exercise the whole live path through a missed failure and an exact rollback.|test_live_at_once and test_train_live|b2928a6365|
|e973ae971f|T-5860 Verify pilot ancestry against an indexed live claim before granting work or lease control.|test_pilotsig|e973ae971f|
|627f4a6aaf|Hold inconclusive lane reruns instead of declaring an empty selection green.|test_lane_land|627f4a6aaf|
|179cba71a7|T-5860 Replace unrestricted pilot shell access with task, lane and project runner rules.|test_pilotsig|179cba71a7|
|d708eae88a|T-5159 Validate terminal QA at two widths and reuse identical rendered stills.|test_panel_qa|d708eae88a|
|ab5c0e2e40|T-5250 Record capture choices, use remaining time for proven local placement and guard child folds.|test_capture_placement|ab5c0e2e40|
|690cb4537a|T-5103 Preserve the first failure in four more retry paths and check all rerun sites.|test_close_affected and test_first_failure_sites|690cb4537a|
|cb65289147|T-5161 Record panel check counts and measure the latest kit faults.|test_measure_kit|cb65289147|
|9aebb06131|T-3926 Save checked worktree bytes to chained private recovery refs with a shared deadline.|test_safe|9aebb06131|
|eb2b5cd980|T-5215 Exercise two-seat review, task mail receipts and runner handover in one isolated project.|test_council_e2e|eb2b5cd980|
|6b4cef49ca|T-5162 Version and verify drawing digests for 34 panel kinds.|test_panel_pins|6b4cef49ca|
|d784b27814|Load the shared test harness before importing Sampo in isolated verification workers.|test_live_at_once and test_pm_trace_reach|d784b27814|
|1d0a0f8c3c|T-5163 Document the panel kit, Board inputs and drawing checks.|test_panel_docs|1d0a0f8c3c|
|c732e8c101|T-3926 Prepare for reboot under an independent pause and report validated checkpoints once.|test_safe|c732e8c101|
|ff12cbd327|Document listing deferred tasks and previewing revival on the planning page.|test_site_features and test_site_commands|ff12cbd327|
|a5a763f34e|T-5284 Map every README section and site page group to statically verified test names.|test_face_proofs|a5a763f34e|
|84bf873897|Pin the staging, state refresh and local smoke receipt destinations in the privacy inventory.|test_private_sink_inventory|84bf873897|
|2f0140b236|T-3926 Reject symbolic recovery refs before staging and guard a concurrent target swap.|test_safe|2f0140b236|
|00cee4958c|T-3926 Keep boot notes and recovery holds private to each project.|test_safe|00cee4958c|
|fdb97b3963|T-6760 Include the failed-gate close regression in direct test runs.|test_finish_proved|fdb97b3963|
|12ec1af399|Register operator reboot preparation and explain the separate project hold.|test_safe and test_harness_parity|12ec1af399|
|922977df8a|T-5164 Mount validated Board entries and draw bounded cached kit bodies on demand.|test_boardkit|922977df8a|
|fa2a8d525d|Describe measured delivery, local updates and staged verification in the Sampo map.|test_docs.MapShards and test_map_room|fa2a8d525d|
|5b78538982|Select specific open Sampo batches in one scan and refuse incomplete test plans on request.|test_sampo_queue_checks|5b78538982|
|95d87089ff|Check the native fallback boundary and update the reviewed Python digest.|test_fast_equiv|95d87089ff|
|0a7e7d9ca5|Acknowledge resume instructions after the child starts.|test_runner and test_serve.ParallelStart|0a7e7d9ca5|
|ad2d14e10d|Preserve the full configured runner when a different background suite is selected.|test_behind_gate_coverage|ad2d14e10d|
|03ce35985d|Recognize supplemental front checks on their exact merged tree at release.|test_behind_gate_coverage and test_ship_behind_pass|03ce35985d|
|14babee345|Draw recent events and registered project summaries.|test_boardspecs_projects|14babee345|
|53bb1ab3b7|Score nearby replies without treating weak misses as contrary instructions.|test_ahead_elsewhere|53bb1ab3b7|
|dc71f8100c|Scope Board jobs and milestones to the visible projects.|test_live_all|dc71f8100c|
|438e33191a|Bound each generation input independently.|test_kalevala_inputs|438e33191a|
|2e26f6cc4b|Measure observed outcomes and action proportions.|test_measure_foresight|2e26f6cc4b|
|d8bc83a852|Authorize each SVG before returning even a cached response.|test_live_panel|d8bc83a852|
|ce060e9102|Check kit fields in both snapshot inventories.|test_live_all and test_live|ce060e9102|
|5817086998|Claim prediction and turn once before asking the caller to hold.|test_ahead_wake|5817086998|
|edc708aee9|Persist the bounded draw with its driver-owned milestones.|test_kalevala_moons|edc708aee9|
|c186a8f0c7|Merge only edited layout fields across a stale page.|test_live_panel.LayoutMerge|c186a8f0c7|
|4dd3e6f14e|Pack a complete visible row across spans and hidden panels.|test_board_slots|4dd3e6f14e|
|a829c1d0aa|Require fresh tower results and review recorded actions.|test_kalevala_giant_run and test_kalevala_review|a829c1d0aa|
|44a81b025b|Recheck the exact Stop ticket and idle state before waking.|test_ahead_wake|44a81b025b|
|94af239313|Use the current brief index on rebuild and subsequent reads.|test_hooks.ActiveIndexNoStat|94af239313|
|3d53fe3f6c|Mount project and event images with accessible still views.|test_board_mount|3d53fe3f6c|
|8e1b546736|Register the idle observer beside the existing wait timer.|test_ahead_wake and test_docs|8e1b546736|
|5a1f243c07|Express cache inputs as reads and retain the guard rules.|test_guard_sampo and test_guard_cases|5a1f243c07|
|420650f695|Keep generic tagging out of automatic context suggestions.|test_callcards.TaskRanked and test_smith_cards.Portable|420650f695|
|a3612fb481|Check the landed fraction while work is runnable and make close resumable.|test_kalevala_generation|a3612fb481|
|0cff8aa501|Clear both session and evidence aliases in isolated children.|test_core.SampoEnvNames|0cff8aa501|
|0b4b44b9ff|Repeat the visibility check after a Board collection.|test_live_panel|0b4b44b9ff|
|091921a271|Document the council command and decisions.|test_docs|091921a271|
|1b202a95b0|Check liveness at the watch cleanup helper.|test_ship_waits_for_ship.Liveness|1b202a95b0|
|8bd7564a01|Update the line-reader audit for mail ordering.|test_lanepilot.LastLineReaders|8bd7564a01|
|9033be0e00|Separate local blocked summaries from external redaction.|test_private_terms.Unreadable|9033be0e00|
|24f6db3eee|Provide labelled knowledge fixtures to the release doctor.|test_board_verbs.BoardVerbs|24f6db3eee|
|fe589b9916|Exclude demo and release check from caller maintenance and CPU accounting.|test_demo|fe589b9916|
|732e1ed876|Apply live generation widths and measured depth costs.|test_kalevala_depth_run|732e1ed876|
|be4503bcc8|Preserve attributable work on a recovered review branch.|test_lanes.LaneNewBase|be4503bcc8|
|2ded52de09|Support controlled moon draw, grounding and status.|test_moons_verbs|2ded52de09|
|13510d8224|Render retained evidence and test synthetic keep through export.|test_moons_at_scale|13510d8224|
|53515e0568|Share low-priority runner selections at the lower priority.|test_sampo_queue_checks|53515e0568|
|83ca32ff53|Bound timer fill and check pressure, locks and cooldown.|test_moons_night|83ca32ff53|
|b624f2ddee|Mount authorized Network images with text routes and Forge support.|test_live_net_kit|b624f2ddee|
|35459d449c|Fail closed on unreadable job terms.|test_live_all|35459d449c|
|eba882fe4d|Refuse stale grades and modified generation criteria.|test_kalevala_close|eba882fe4d|
|517e99c7e9|Name the private review helper under the public module.|test_docs.PluginFiles|517e99c7e9|
|52c4d80b22|Anchor release demo files in their temporary home.|test_private_sink_inventory|52c4d80b22|
|d12b510a7e|Keep one map entry for the generation review helper.|test_docs.MapShards|d12b510a7e|
|2dae6712eb|Gate attributed public additions and record explicit follow-ups.|test_wired_gate|2dae6712eb|
|53104e934b|Default to lazy summary images, retaining detailed controls.|test_live_offkit|53104e934b|
|99a018c37e|Recover interrupted stack ticks and bound the compaction reminder.|test_kalevala_rounds and test_kalevala_journal|99a018c37e|
|af3ad053dc|Read one consistent listing per frame and expire on atomic saves.|test_live.IdleCost|af3ad053dc|
|1d33e50d47|Stop hidden-tab polls and streams until the page is visible.|test_live_page.Page|1d33e50d47|
|d58d214e23|Display the applied budget and actual tower round.|test_rune_page|d58d214e23|
|e6f9913f71|Index the internal restart journal.|test_docs.MapLineForm|e6f9913f71|
|1181d771e6|Include declarative verbs and their default handlers in the graph.|test_cli.VerbModules and test_wired_gate|1181d771e6|
|09c5f7629f|Invalidate a cached pass when a previously used exemption is withdrawn.|test_smith_keep_passing|09c5f7629f|
|db22ecd5ee|Use synthetic fields to test loop-local read handling.|test_guard_pipes.IfsReview2|db22ecd5ee|
|0771884ed7|Distinguish no generation parent from a parent with no children.|test_kalevala_landed|0771884ed7|
|17a37c4051|Prove repeated drift files one task using the latest sample.|test_scorecard|17a37c4051|
|ed566c10f0|Restore the read-only status alias. Keep paired with 2ded52de09.|test_moons_verbs|ed566c10f0|
|a2b8db8ac5|Use compact vector offsets and approximate candidate lookup at scale.|test_moons_vectors|a2b8db8ac5|
|cda39f2916|Share one successful scan across next and its self-checks.|test_next and test_selfcheck|cda39f2916|
|5eb7f3f83b|Track limit reasons and bound lock-contention retries.|test_lanes.WhyWaiting and test_parallel|5eb7f3f83b|
|a518afc547|Index vector storage under moonscale.|test_docs.MapShards|a518afc547|
|69db4820a4|Check the exact destinations of both vector writers.|test_private_sink_inventory|69db4820a4|
|dce9af02ff|Detect a week at the exact boundary and retain unknown ages.|test_core.BlockedOver7Days|dce9af02ff|
|a72a3e6222|Prove wiring on a smaller graph where possible.|test_wired_gate|a72a3e6222|
|066b6be92c|Honor explicit and existing installation locations.|test_home_text|066b6be92c|
|97646e3955|Keep one legacy installation note.|test_home_text.Docs|97646e3955|
|adf056fdec|Cache registered machine health with the conductor.|test_boxes|adf056fdec|
|0c4a9165b0|Trace literal night job arguments and unambiguous aliases.|test_wired_list|0c4a9165b0|
|d0adacc095|Repair only recognized moved command links and respect explicit paths.|test_setup_home|d0adacc095|
|8cc412ec57|Use cached health for status and doctor.|test_boxes|8cc412ec57|
|ed154dc160|Align home paths across prompts, templates and evaluation fixtures.|test_home_text|ed154dc160|
|782b005e67|Respect offline holds and remove session IDs on fleet refresh.|test_boxes|782b005e67|
|ecb3807605|Require qualified opt-ins for ambiguous additions.|test_wired_close_gate|ecb3807605|
|87f2f5a37d|Deduplicate static and runtime reports of one unused verb.|test_unwired_default_path|87f2f5a37d|
|3e48ffacd5|Reserve one daily automatic census before dispatch.|test_census_nightly|3e48ffacd5|
|35fa6ca8de|Attribute a verified parent merge to its landed children.|test_big_land|35fa6ca8de|
|322651a0b1|Draw bounded job paths and scoped results.|test_boardspecs_jobs|322651a0b1|
|768cbd9c64|Measure priority acceptance and time behind ordinary work.|test_express_measure|768cbd9c64|
|c99cae4421|Draw open task trees before completed trees.|test_boardspecs_work|c99cae4421|
|082147d421|Recheck child proof and integration gates before landing.|test_big_land|082147d421|
|d684533f89|Prepare candidate integration without changing the branch on failure.|test_big_land|d684533f89|
|10bea1b1e6|Bound and draw device and benchmark results.|test_boardspecs_deck|10bea1b1e6|
|ebfa5a5edd|Pin installer path reads and managed link destinations.|test_private_sink_inventory and test_state_write_inventory|ebfa5a5edd|
|10e260fd8e|Require fresh terminal rendering at close.|test_seen_terminal|10e260fd8e|
|80ab696e94|Index drawings and verify snapshot reads.|test_board_docs|80ab696e94|
|c377b8e3ac|Protect priority work during adoption, planning and interrupted folds.|test_express_not_folded|c377b8e3ac|
|1bf145a124|Compare stale captures with an exact matching plan.|test_tidy.StaleCapturesDryRun|1bf145a124|
|826dac63a4|Admit performance and security work past both queue limits.|test_express_lane_queue and test_express_first_train|826dac63a4|
|2b4efb03aa|Compute dependent counts before visiting parents.|test_gating_roots|2b4efb03aa|
|0321ffe280|Recover only a matching staged integration and reject unrelated edits.|test_big_land|0321ffe280|
|07ffbab65b|Cache panel frames keyed by width and visibility.|test_modkit|07ffbab65b|
|82597520bd|Read archive history once per routing decision.|test_lanes.RedoGuard|82597520bd|
|744aa5411f|Reuse one slot decision for the selected side task.|test_drive_express_offer|744aa5411f|
|5f0554a749|Restrict the executable search path exception to PATH.|test_ptier_audits.LinkedTestsMustHaveRun|5f0554a749|
|4d9d05bf53|Run the integration lint again on edited instructions.|test_big_land|4d9d05bf53|
|717f946d0e|Match complete task IDs in routing evidence.|test_lanes.CheapestModelDefault|717f946d0e|
|6c0f6a2d1d|Track the single batched routing reader in the audit.|test_core.VerifiedSteers|6c0f6a2d1d|
|78f138704e|Withhold cheaper probes when reversion history is unknown.|test_lanes.ExecutionArchitecture|78f138704e|
|2f2b998485|Index generation and vector cache modules and add compatible imports.|test_rename_aliases|2f2b998485|
|8b16c3c6cb|Collect project jobs outside the polling path.|test_jobsview|8b16c3c6cb|
|7e4fc32e8c|Preserve the supervisor child ID for checked local handoffs.|test_serve.CodeHandoff and test_serve.Failover|7e4fc32e8c|
|82d0a66f65|Cite routes detected from filenames.|test_stackrepos|82d0a66f65|
|69ed83094f|Combine benchmark preparation and keep timed calls cold.|test_fanout_baseline.BenchSetup|69ed83094f|
|af51f41a63|Draft diagrams from cited local files.|test_readme_draft|af51f41a63|
|503c1356a7|Require independent proof and save each member before counting completion.|test_lanes.BatchTasksPerWorker|503c1356a7|
|b8769dbb26|Require one measured attempt to satisfy both budgets.|test_fanout_baseline.CostRetry|b8769dbb26|
|32dcaccfb7|Register the panel and job snapshot modules.|test_docs.PluginFiles|32dcaccfb7|
|88fbd1774f|Restore task-addressed mail during handoff.|test_bus_agents.TaskMail|88fbd1774f|
|93703836a0|Keep child activity out of the lead-hours denominator.|test_cpu_budget_gate|93703836a0|
|ec218bea3f|Preserve README prose, markers and line endings.|test_visuals_place|ec218bea3f|
|65b3a053ae|Count unconfirmed updates as misses and validate recipient counts.|test_measure_merge_reach|65b3a053ae|
|c94282022d|Keep readable mail across damage and reload.|test_mail_monitor_reload|c94282022d|
|50be59eac7|Include compatible earlier work when a later member bridges scopes.|test_lanes.BatchTasksPerWorker|50be59eac7|
|d16e8564f1|Show per-call CPU allowances at observed rates.|test_cpu_allowance_share|d16e8564f1|
|8c5e1b236b|Reuse the plugin fingerprint until the revision changes.|test_reach_within_minute|8c5e1b236b|
|4a5e3c1478|Remove inherited session IDs from detached box work.|test_box_push_live|4a5e3c1478|
|8708564576|Preserve reload advice on removed rules and long file lists.|test_reload_advice and test_reach_sessions_bus|8708564576|
|783669599f|Check actual CPU records through forecast aggregation.|test_cpu_self_record|783669599f|
|c19f2bffa0|Run the candidate smoke probe in disposable directories.|test_lanes.NeverDevelopLive|c19f2bffa0|
|c0aad01cc4|Require matching CPU evidence for a hook timing.|test_hook_budget_gate|c0aad01cc4|
|7c4875c60d|Revalidate the control pin after candidate smoke.|test_lanes.NeverDevelopLive|7c4875c60d|
|4fc746d4d0|Reject unsuccessful render evidence and cover terminal panes.|test_terminal_surface_gate|4fc746d4d0|
|dda067811f|Register the figure placement module.|test_docs.PluginFiles|dda067811f|
|5d80b99825|Match the status display cost to its recorded native decision.|test_rust_decision_record|5d80b99825|
|bfe3d9bb1e|Skip ineligible comparisons before probing or creating worktrees.|test_local_shadow.SkipStartsNothing|bfe3d9bb1e|
|0d824e4f10|Recheck branch identity and interrupted operations before resuming a lane.|test_lanes.ResumeAfterPowerCut|0d824e4f10|
|1ed329d70c|Disambiguate equal-second render evidence with path-specific trees.|test_surface_run_gate|1ed329d70c|
|1018a0300a|Persist reasons for skipping the test writer before launch.|test_lanes.RedFirstDecides|1018a0300a|
|7a57df0e5a|Reject empty cached findings and retry an empty change request.|test_lanepilot|7a57df0e5a|
|96a48c18ea|Resolve both configured surface paths and scoped page renders.|test_surface_run_gate|96a48c18ea|
|86d1e8add9|List finished branches missing from trunk and their holds.|test_lanes|86d1e8add9|
|dbd32939a9|Tie terminal proof to the last edit.|test_proof|dbd32939a9|
|db918a4260|Exercise both outcomes of a local medium finding.|test_lanepilot|db918a4260|
|512e3b9e54|Report verified pace and separate holds in runway.|test_lanes|512e3b9e54|
|892fb6ebff|Stamp checks with the input tree and require stamped terminal renders.|test_hooks|892fb6ebff|
|96580e4978|Expire quiet waits in both pilot modes.|test_pilotsig|96580e4978|
|66c4a0d156|Coalesce sweep changes and launch once after unlock.|test_lanepilot|66c4a0d156|
|359eb5a553|Preserve model exam citations during backend discovery failure.|test_doctor_live|359eb5a553|
|95d6b7ffc2|Honor the caller lane when selecting check configuration.|test_cli|95d6b7ffc2|
|6e0471a324|Reuse the identical failed postmerge attempt before an independent revert check.|test_red_pin_revert|6e0471a324|
|6dfdea0478|Require genuine nonbaseline placement samples.|test_capture_live, test_placebench|6dfdea0478|
|52debe2d74|Explain weekly limits alongside in-flight work.|test_lanepilot|52debe2d74|
|20c3e39d9b|Find owner and return from a single ordered ledger view.|test_cli, test_lanes|20c3e39d9b|
|e52a2e3e6b|Load test fixtures before Sampo imports.|test_red_pin_revert|e52a2e3e6b|
|c24dd196bb|Block promotion after a failed completion handler or a silent fallback.|test_hook_smoke_front, test_train_hooksmoke|c24dd196bb|
|d2a0c7133d|Retain explicit capture tags during classifier failure.|test_capture_place|d2a0c7133d|
|e876838a5d|Trace a deferred check to the exact landed commit.|test_live_interaction_only|e876838a5d|
|2255b982cd|Inspect changed lane component source and exact paths.|test_concerns|2255b982cd|
|4effd5ec9d|Measure acted and declined findings per model and lens.|test_lanepilot|4effd5ec9d|
|0903f12dd0|Record one project benchmark aggregate per report.|test_yardstick_cli|0903f12dd0|
|6989432a0d|Check the speed gate against partial hook edits.|test_lanes|6989432a0d|
|85cda32150|Screen low-precision findings with a capped read-only review.|test_lanepilot|85cda32150|
|ae9a5efa57|Read stamped local records without new diagnostic runner processes.|test_close_first_failure, test_hash_cache_everywhere|ae9a5efa57|
|c9ca251f66|Expose signed gaps and bounds from paired snapshots.|test_measure_yardstick|c9ca251f66|
|ac427489ec|Rebuild pinned long tasks without changing answers or routing.|test_long|ac427489ec|
|af17038388|Test selective reuse and full release checks together.|test_hash_cache_everywhere|af17038388|
|d77a113951|Verify README and project figures against their sources.|test_visuals_check|d77a113951|
|c2178e85dc|Bound findings and rulings across review rounds and restarts.|test_lanepilot|c2178e85dc|
|f1eea98694|Pin comparison tasks and pair only matching eligible results.|test_yardrun|f1eea98694|
|3562a93ee9|Fetch cold Board statistics off the initial response path.|test_live|3562a93ee9|
|0ac2c9b674|Load a single brief for a named pilot and verify process identity.|test_pilotsig|0ac2c9b674|
|bd5866dfc9|Expose pinned comparisons via the CLI.|test_yardrun, test_yardstick_whole|bd5866dfc9|
|8733732e7d|Reject malformed scores and preserve the latest valid pair.|test_yardstick|8733732e7d|
|5ef2835ee4|Use private Rust cache wrappers and respect opt-outs.|test_cargo_lanes|5ef2835ee4|
|f911f3da2e|Produce and check figures with explicit screenshot inputs.|test_visuals, test_visuals_stacks|f911f3da2e|
|c3b4b37dc8|Update figure instructions to use checked commands.|test_visuals_skills|c3b4b37dc8|
|5a63dfaffa|Bind the second opinion to the approved unpriced local profile.|test_claude_gate, test_council_smith|5a63dfaffa|
|692208de4e|Share verification slots with ordinary commands and reserve CPU headroom.|test_budget, test_cpu_cap_count, test_slots|692208de4e|
|0b79de46dc|Show live slot holders and clear released rows.|test_budget|0b79de46dc|
|bd57b13b61|Block stale recovery over staged and unstaged policy changes.|test_hook_last_good|bd57b13b61|
|27adce91eb|Identify private Rust shim writes in the destination audit.|test_private_sink_inventory|27adce91eb|
|483fb90f75|Register visuals under visual tools.|test_harness_parity|483fb90f75|
|0a3d923ede|Register the paired runner and compatibility import.|test_rename_aliases, test_docs|0a3d923ede|
|9698fd5af3|Prepare the writer index outside guarded hooks.|test_guard, test_guard_writer_index|9698fd5af3|
|634b8e4725|Explain bounded safe retries after call failures.|test_callcards.NextStep|634b8e4725|
|d7cd060240|Measure daily guard rewrites including archives once.|test_measure_refusals|d7cd060240|
|5486d9c92d|Keep guard rewrites separate from spending grants.|test_false_refusals, test_risk_collisions|5486d9c92d|
|20714e05dd|Exclude private stores from cleanup and resume text.|test_lane_brief|20714e05dd|
|8abaf78dfc|Deduplicate stop causes until the lane returns.|test_lanepilot_fix|8abaf78dfc|
|b91ee4da6d|Explain skipped dormant lanes without restarting them.|test_lane_stall|b91ee4da6d|
|9f3c239030|Persist the recovery refusal for that builder and review.|test_recover_cause|9f3c239030|
|5415779cd3|Detect missing or failed scans on builder returns.|test_agent_report_cap|5415779cd3|
|3009d3e969|Check the order of successive train heads.|test_train_ship_order|3009d3e969|
|0accc0cf36|Require auto mode, a task grant and fresh green proof for a stale train head.|test_train_ship_order|0accc0cf36|
|4a6cdee890|Confine installer testing to the correct state and home.|test_docs.E2EScriptMap|4a6cdee890|
|9328370aa8|Give every timeout retry its own run record.|test_suite_hygiene.IncompleteNotFailed|9328370aa8|
|de8797ef2e|Isolate scenario state and clone paths from the operator.|test_docs.E2EScriptMap|de8797ef2e|
|cda135582d|Trace offline end-to-end script dependencies from probes.|test_docs.E2EScriptMap|cda135582d|
|699e8a12b1|Check retained worktrees under the task claim and show unresolved merges.|test_land_merged.MergedOpen|699e8a12b1|
|a0cae09bd2|Add explicit soft pause deadlines and default only fresh soft agent pauses to one hour.|test_pause_until|a0cae09bd2|
|e1ca3a6330|Derive large plan scope under existing approval rules and identify missing inputs.|test_serve.Scopeless|e1ca3a6330|
|7f6a050525|Reject a second invalidated writer snapshot in test setup.|test_guard_writer_index.Index|7f6a050525|
|7e03ed2722|Treat zero hook samples as absent evidence.|test_doctor.ZeroRuns|7e03ed2722|
|9161134ee0|Bisect on an unchanged, confined, read-only card checker.|test_bisect_hunks|9161134ee0|
|d9033be553|Use the real class total and count only finished classes.|test_check_paths.CutOffDeadlineFromRecorded|d9033be553|
|c95e7a6219|Share tool outcomes and status marks.|test_row_faces|c95e7a6219|
|decaf8221d|Keep unmeasured steers open until linked checks exist.|test_steer.ClaudeModelBenchZero|decaf8221d|
|1ffc6ba279|Exercise evidence loops and file-based wrapper restrictions.|test_hooks.RunsWideRunFile, test_guard_sampo.LoopEvidenceAc|1ffc6ba279|
|7e1f377de8|Preserve the original lift time on repeat and refuse invalid timestamps.|test_pause_until|7e1f377de8|
|4018f2c443|Show bounded job results, gauge and queue rank.|test_mod_jobs|4018f2c443|
|9d07e2fb2a|Archive the single untracked ANDON note on a proven merged close.|test_lane_land.AndonClose|9d07e2fb2a|
|eea46b1102|Budget the mod check separately and retry only the timed-out stage.|test_suite_hygiene.AffectedModOwnBudget|eea46b1102|
|1c14db0f83|Recover the model pin or original alias after a downgrade.|test_model_current|1c14db0f83|
|e13f85fa85|Check the visible index on unrecorded worktrees before recovery.|test_land_merged.MergedOpen|e13f85fa85|
|f949be9f39|Audit project and model inputs on the precise benchmark handlers.|test_guard_option_inventory|f949be9f39|
|bd44c7c23a|Isolate the test account home and reject unresolved home-write exceptions.|test_state_write_inventory|bd44c7c23a|
|70df0f09a6|Use private source copies for concurrent writer decision fixtures.|test_guard_writer_index|70df0f09a6|
|a23c6123a6|Separate the saved remote field name from executable aliases.|test_rename_scan|a23c6123a6|
|d3cfcf955d|Rename the mod test and account for remaining legacy paths.|test_old_names, test_mod_rename|d3cfcf955d|
|442e77ff89|Use the Board feed and reuse matching frames.|test_mod_kitpane|442e77ff89|
|1fb3cb35b9|Remove duplicate painters while keeping the live station map.|test_mod_kitpane|1fb3cb35b9|
|deda15e13d|Group option, private sink and state inventories under original method IDs.|test_inventories|deda15e13d|
|9a66cf84f2|Share the hook deadline between state reads and saves.|test_hooks.HookDeadline|9a66cf84f2|
|6047af0e1d|Test the single wide check and actual recording order of lane fixtures.|test_suite_hygiene.RecordAfterCommit, test_suite_hygiene.BuilderChecksTakeLaneSlots|6047af0e1d|
|eaba1f58ac|Reuse scaled frames in three detail views.|test_mod_details|eaba1f58ac|
|d89f9dc417|Mark cropped generation input text.|test_kalevala_giant|d89f9dc417|
|9e9e340a62|Use the actual displayed child count in overflow text.|test_panel_feed|9e9e340a62|
|2142f32d32|Show omitted snapshot counts in reboot notes.|test_safe|2142f32d32|
|d051d83627|Initialize the UI tests in independent workers.|test_mod_jobs, test_mod_kitpane, test_row_faces|d051d83627|
|b64100d9bf|Keep reboot checkpoints separate from new operator pauses.|test_pause_until, test_safe|b64100d9bf|
|e54196caf9|Avoid painting the frame twice when a host draws its caption.|test_panel_cells|e54196caf9|
|eb7c4c9e16|Isolate the ahead observer wait override in test children.|test_run.EnvClassified, test_ahead_wake|eb7c4c9e16|
|33b53ae135|Use deterministic free-space data in the fallback copy test.|test_disk_pressure.NoRealDisk, test_core.FallbackCopy|33b53ae135|
|abeca7c1fa|Check parser cache boundaries with direct AST edits.|test_parser_segments.SameRuleAsRun|abeca7c1fa|
|510522a394|Make lazy fold action dependencies explicit.|test_fold_cli, test_fold_propose, test_fold_apply|510522a394|
|a4ca8ef01a|Remove the unused duplicate project color hash.|test_suite_hygiene.DeadFunctions, test_boardkit|a4ca8ef01a|
|499f5e5eed|Document all model purposes and the graded card holdout command.|test_hands_doc|499f5e5eed|
|c3a664e45f|Document explicit and automatic local second reviews.|test_site.CodePageCoversFmCode|c3a664e45f|
|d61c07d050|Verify the old install path at the linked migration instructions.|test_docs.SampoFrontDoor, test_home_text.Docs|d61c07d050|
|eaf156b3d1|List the checkpoint, deferred review and visual commands in their help tiers.|test_showcase.Shape|eaf156b3d1|
|8fdeeebc9b|Read both forms of the screenshot command in the session guard.|test_guard.KnownVars|8fdeeebc9b|
|e9c3f83bf3|Test both low priority names and precedence.|test_budget.SharedBudget|e9c3f83bf3|
|eafc4a5a8c|Guard the shared screenshot launcher before spawning.|test_readme.LaunchGuard, test_readme.Shots|eafc4a5a8c|
|89bdf66e31|Count only the latest Steward label per task.|test_steward_rows|89bdf66e31|
|bfc00855e2|Score every lead locally and retain the queue cap.|test_steward_triage|bfc00855e2|
|8dc2a480dd|Stop after three matching complete failure vectors.|test_lanes.SearchCollapse|8dc2a480dd|
|4bea67ce55|Stop weekly model comparisons at a clear verdict.|test_local_shadow.ShadowSequential|4bea67ce55|
|9473814898|Evaluate later examples and opt-in held-out projects.|test_steward_exam|9473814898|
|90b4f05d05|Require a measured win for local intake and keep CPU decisions local.|test_steward_live|90b4f05d05|
|63e9d23570|Rank pinned candidates against the same confined checks.|test_cli.SelectVerb|63e9d23570|
|7e73deb908|Show missing training, exam and timing data.|test_steward_status|7e73deb908|
|b79936bd90|Check Steward queue behavior, CPU limits and docs.|test_steward_docs|b79936bd90|
|cdddbe3913|Draw terminal panels from the shared feed and remove duplicate painters.|test_code_kit|cdddbe3913|
|b3298e5e13|Check terminal and desktop dispatch in an offline host.|test_mod_kitpane|b3298e5e13|
|65a058691f|Bind candidate selection to the evaluated examples and tips.|test_lanes.DistinguishingRace|65a058691f|
|186d0368a7|Preserve Board column spans and scroll counts in Smith.|test_panel_cells|186d0368a7|
|d0f038579c|Count rework per landed lane including lanes with none.|test_targets|d0f038579c|
|8620e70af2|Scope guard mutation checks to changed functions.|test_modmutate.ChangedLines|8620e70af2|
|9c4d7ce5cf|Preserve a gate refusal without charging clean audit lenses.|test_lanepilot|9c4d7ce5cf|
|ebd0a0ab8b|Check map and skill size while editing regular files.|test_onwrite|ebd0a0ab8b|
|6d14597f57|Replan repeated recoveries through the existing parked-lane ladder.|test_lanes.ReworkRoute|6d14597f57|
|aa769dc6f9|Read installed Python signatures offline.|test_deps|aa769dc6f9|
|cc49ea8dc0|Keep recovery previews read-only and assign builder identity at launch.|test_recover.RecoverDryPure|cc49ea8dc0|
|1106b0e3cb|Preview or reverse explicit retirement of unused cards.|test_callcards.Prune|1106b0e3cb|
|736d702aba|Explain each returned lane without dispatching it.|test_lanes.StuckTable|736d702aba|
|83b8abbc86|Check hook call paths into helpers and name the relevant preflight.|test_lanes.SpeedHookPath|83b8abbc86|
|c088f66df2|Register candidate selection and the Steward exam.|test_showcase.Shape|c088f66df2|
|d8c4385d50|Account for environment changes before judging runner trust.|test_guard.ExportedPath|d8c4385d50|
|0f284d2cd2|Inspect decoded commands from explicit candidate examples.|test_guard_option_inventory.FixedGaps|0f284d2cd2|
|1e76d555b9|Charge attachment work to the original capture budget.|test_capclass_wire|1e76d555b9|
|fbee5525ca|Reject checker mutations missed by the card tests under one deadline.|test_cardauthor|fbee5525ca|
|484ce4db5a|Recognize duplicate land requests only for exact locked tips.|test_lanes.AnotherLand|484ce4db5a|
|6d8e548399|Limit retries to matching failures in a complete runner log.|test_sampo_queue_checks|6d8e548399|
|fcb927785a|Exercise all five placement outcomes and fallback.|test_placed_at_capture|fcb927785a|
|bf88fc358c|Check the budget on empty model replies and remove an exemption.|test_stop_fixes|bf88fc358c|
|9d1c89ae39|Exercise every Steward head through the documented paths.|test_steward_whole|9d1c89ae39|
|629ffa891b|Keep model identity in thinking-arm scores.|test_localruns.Score|629ffa891b|
|359b3d965a|Keep script policy decisions consistent and diagnostics private.|test_guard_pipes.ScriptPipeShell|359b3d965a|
|3f4caf50b7|Exclude stale comparisons after a malformed or missing arm.|test_yardrun|3f4caf50b7|
|02135ccec3|Keep bare and numbered ideas in the existing parser.|test_ideas|02135ccec3|
|ecdf51e66f|Keep skipped or missing checks from proving a repair.|test_prove.TestOnlyBaseline|ecdf51e66f|
|586ff5b09a|Require credible improvement for each local decision.|test_steward_decide|586ff5b09a|
|a61f0992fc|Defer guard regex compilation until first use.|test_core.LazyPatterns|a61f0992fc|
|6e6b627944|Confine stage output to owned, unlinked regular temp files outside home.|test_hooks.StageClock|6e6b627944|
|8f1ddd6c56|Classify statically resolvable protected state writes.|test_guard_writer_index|8f1ddd6c56|
|3d44f93b35|Use the same three missing scans at acceptance and hold.|test_canary|3d44f93b35|
|fd4e9cc902|Restrict partial output reads to a checked descriptor in one session.|test_compact.OutFetch|fd4e9cc902|
|39bbae4d4d|Remove terminal controls from review and failure fields.|test_control_bytes|39bbae4d4d|
|15afef22d2|Reject injected headings and new unsafe brief headers.|test_control_bytes.ForgedHeading|15afef22d2|
|d83dc12d56|Preserve newer pilot feedback across lock contention.|test_lanes.BusyLock|d83dc12d56|
|b2aca90782|Keep sensitive calls visible in a mixed source line.|test_redact_sites.ExecSpan|b2aca90782|
|25dfc7ea6f|Exercise denial handling through retry and cost logging.|test_lanepilot_fix.GlobDenial|25dfc7ea6f|
|ec4372cfb4|Flag expected failures and skip exceptions during review.|test_audit.Weakened|ec4372cfb4|
|5ad7914c33|Bound directory turns by the remaining planner budget.|test_serve.PlannerDirectoryCap|5ad7914c33|
|afb393e01b|Redact truncated keys and tokens split by invisible formatting.|test_redact_sites.PemNoEnd|afb393e01b|
|8e2f547e19|Require recent same-session evidence before deeper output cuts.|test_compact|8e2f547e19|
|9c1cc87461|Require explicit data selection after an incomplete scan.|test_dataproof|9c1cc87461|
|2d4404b6f8|Redact logs and report fields before shortening.|test_redact_sites.Sites|2d4404b6f8|
|04f37657fe|Evaluate idle scheduling from snapshots only.|test_idle_night|04f37657fe|
|d91fcf015a|Classify the staging-only checker write.|test_private_sink_inventory|d91fcf015a|
|7f54cc0bc0|Pin the account-home refusal to one lookup.|test_state_write_inventory|7f54cc0bc0|
|b1d1870093|Register saved output and rebalance the file map.|test_map_room|b1d1870093|
|189ce28a13|Refuse sensitive automation definitions and protect retry records.|test_automations|189ce28a13|
|6596665f03|Refuse private panel definitions without exposing their values.|test_custompanels|6596665f03|
|484a9fb01a|Count unkeyed watch starts and reject missing logs.|test_exam.WatchEvidence|484a9fb01a|
|8ed02fc13c|Separate only verified tool-free prompts from the pilot identity.|test_ideas.PromptOnlyEnvironment|8ed02fc13c|
|c8d075da4c|Redact before searching and preserve line coordinates.|test_compact.OutFetch|c8d075da4c|
|76cb746c52|Preview the hourly schedule and exact legacy timer pairs.|test_night_trigger|76cb746c52|
|198cadbd84|Mask contacts before searching a saved output.|test_compact.OutFetch|198cadbd84|
|6a76ce976b|Screen new filenames, examples and drafts before shortening.|test_redact_sites|6a76ce976b|
|63d77f6096|Protect and disambiguate generated evaluation requests.|test_economics|63d77f6096|
|01bc09eb63|Screen stack card previews and requests.|test_redact_sites|01bc09eb63|
|78ba30178f|Require a first-parent sync before carrying an audit.|test_close_gates|78ba30178f|
|0dfe2ab8c4|Check child start time and ownership before a signal.|test_killsafe|0dfe2ab8c4|
|2166bf2d91|Bind pilot and headless ownership to the original process.|test_killguard|2166bf2d91|
|347a7f5582|Keep sensitive unknown arguments out of hints and telemetry.|test_redact_sites|347a7f5582|
|4cd470d8ea|Reject ambiguous review approval.|test_lanes|4cd470d8ea|
|af8ef43bb0|Validate credential references in names.|test_knobs|af8ef43bb0|
|cde68553d1|Require successful Git reads and matching paths for review reuse.|test_lanes|cde68553d1|
|4785e740c3|Preserve eligible ignored leftovers in private storage.|test_lanes.MergedLaneStray|4785e740c3|
|8b291afd24|Reject private scopes and mask setting history.|test_knobs_history|8b291afd24|
|73c353b423|Keep a request for changes across contradictory verdicts.|test_lanes|73c353b423|
|44e58c2b73|Reuse module reads during one rule check.|test_rules_index|44e58c2b73|
|a8ec065fbb|Require a grant for promotion and rollback.|test_control|a8ec065fbb|
|b4a0ac9986|Separate a repaired trunk check from proof on a held commit.|test_lanepilot|b4a0ac9986|
|fe8a3ac9d4|Validate control exports and import paths.|test_control|fe8a3ac9d4|
|aa31e33b8a|File a named landing failure after releasing the lock.|test_land_refused_active|aa31e33b8a|
|e88ba259b2|Compare diagnostic selections and run only additions on request.|test_sampo_queue_checks|e88ba259b2|
|64a4bebb3b|Retain pipeline and wrapper failures as missing evidence.|test_verify_guard|64a4bebb3b|
|3c2efa5444|Describe the hard backlog cap.|test_lane_brief.WhyBacklog|3c2efa5444|
|6334d614f7|Check approved large briefs and refusal at the size limit.|test_lane_brief|6334d614f7|
|ab7b0db0c7|Apply the service rule after parsing wrappers.|test_verify_guard|ab7b0db0c7|
|0ae0c788db|Exercise two test-only cache changes independently.|test_run_cache.TestFileEdit|0ae0c788db|
|eb809c117c|Compile eligible SQLite examples offline and surface incomplete checks.|test_playbook_check|eb809c117c|
|f1e0423afe|Distinguish new failures inside an already failing class.|test_lanes.PrecheckInheritedFailure|f1e0423afe|
|94440f5844|Require meaningful static recipe checks.|test_verify_guard|94440f5844|
|4b7fb46727|Keep steering files under full review.|test_verify_guard.SteeringScope|4b7fb46727|
|5f2f52e083|Check SHA-256 identity for inherited stop records.|test_core.AndonBaseIdentity|5f2f52e083|
|25beaf2881|Classify the new reporting site without allowing a failed landing.|test_train.ExcuseSitesKnownRed|25beaf2881|
|dc415aab27|Repeat the same stale file check across selection and removal.|test_land_merged.MergedStaleEdits|dc415aab27|
|0ed2b02801|Limit and cancel parallel advance checks.|test_lane_train.PrefetchHolds|0ed2b02801|
|cd1212900a|Check access before direct connector discovery.|test_connectors_mcpclient.PermissionFirst|cd1212900a|
|8e79ca96df|Move friction scans outside the lock.|test_friction.LockHold|8e79ca96df|
|5c27c8a487|Redact handoffs and evaluation exports before formatting.|test_out_redact|5c27c8a487|
|ee1c0dabe1|Run settings and model writer regressions inside the test home.|test_sandbox_home|ee1c0dabe1|
|8da0e9a259|Check gateway permissions before discovery.|test_connectors_mcpclient.PermissionFirst|8da0e9a259|
|05d9337666|Use realistic synthetic process identity in five group cleanup tests.|test_pilotsig.KillGroupPid|05d9337666|
|341f6a72a5|Give the disposable second Git checkout its own identity.|test_lanes.UnshippedCount|341f6a72a5|
|e3701fc311|Find the installed browser from an isolated test home.|test_lanes.DomSvgBoxExtraction|e3701fc311|
|5d9c69386b|Retry pilot lock acquisition without replaying writes.|test_pilotsig.BusyLock|5d9c69386b|
|dd82d213b2|Revalidate held connector actions before use.|test_connectors_mcpclient.PermissionFirst|dd82d213b2|
|bf5fccf7e1|Bound deferred cost records and count drops.|test_cost.TurnWasteSpoolCap|bf5fccf7e1|
|65a8b368a0|Wait for an actual fresh pilot reading before resuming.|test_serve.HollowDeadEnd|65a8b368a0|
|c87549e358|Measure first brief overlap and complete fortnight cohorts.|test_solving.Replay|c87549e358|
|2e898d341e|Date landing output and avoid duplicate refusal logs.|test_land_settle.LandLogStampsDate|2e898d341e|
|9345aac9bf|Share a single brief snapshot across scorecard metrics.|test_scorecard.Scorecard|9345aac9bf|
|1879181760|Route the last retry before counting the launch.|test_serve.ResumeYieldPool|1879181760|
|9fe2ecb2f1|Stream close evidence and read only surviving tasks.|test_solving.Streaming|9fe2ecb2f1|
|6695147fbd|Expose blocked escalations while prioritizing active ones.|test_lanepilot_fix.NoCommit|6695147fbd|
|62e66bc685|Share one return index across stopped lanes.|test_subagent_rows.BuilderReturns|62e66bc685|
|1be1c7dbb8|Validate one bounded card snapshot against the manifest name.|test_callcards.Exchange|1be1c7dbb8|
|5957b7688f|Prove session ownership and stop redundant reviews.|test_lanepilot.Exhausted|5957b7688f|
|5f20ad920c|Preserve edits and isolate newly imported conflicting bytes.|test_callcards.Exchange|5f20ad920c|
|af0777db59|Read comparison and outcome history together.|test_cost.BuilderParity|af0777db59|
|fce8d35dfb|Treat broken worker measurements as unknown.|test_workers.Scheduler|fce8d35dfb|
|25ba0144e5|Recheck recovery limits inside each dispatch lock.|test_serve.KeptLanes|25ba0144e5|
|8c66bda9f2|Show CPU measurement dates and uncovered days.|test_measure.CpuPerLane|8c66bda9f2|
|2798a90379|Verify capped express ordering and moving tip exclusion.|test_express_lane.ExpressLand|2798a90379|
|25de8b0719|Cap acquisition at three attempts even on instant failure.|test_pilotsig.BusyLock|25de8b0719|
|b48eff28e5|Capture a sustained idle queue once when enabled.|test_serve.PoolSelfCapture|b48eff28e5|
|d03b39cd06|Include retained rotations and state the measured window.|test_cost.RetainedUsage|d03b39cd06|
|cecb90ca15|Keep local model cards on loopback after a failed backend.|test_callcards.ModelStep|cecb90ca15|
|58724fc38a|End a failing idle capture after three attempts per streak.|test_serve.SelfCapture|58724fc38a|
|f8ed2fad7a|Save class allowances from measured landed builders.|test_cost.BuilderBudget|f8ed2fad7a|
|1c9c3a06a1|Reuse a warm worker for verified fixture shims only.|test_cli_speed.FixtureCalls|1c9c3a06a1|
|53e6df3a1b|Hold new exploration at the measured allowance, retaining ordinary gates.|test_hooks.LaneTokenBudget and test_fast_equiv.Reads|53e6df3a1b|
|a7900e13a0|Exercise priority handling on adoption and refusal.|test_express_adopt|a7900e13a0|
|c7b4e44770|Test folding through final queue counts.|test_fold_whole|c7b4e44770|
|002295d829|Offer bounded, checked base excerpts in the working set.|test_lanes.BriefCarriesCode|002295d829|
|d2d775c492|Recover kept lanes only from the correct run log.|test_lanes.RecoverLog|d2d775c492|
|9c0b5b2666|Keep active scope and different test roots out of green exemptions.|test_check_paths.CheckSkip|9c0b5b2666|
|26693ada39|Share bounded check slots with manual reruns.|test_check.HoldRerunQueuesInAcceptRunner|26693ada39|
|337570a060|Keep timeouts through unrelated updates, with six-hour expiry.|test_land.HandCloseRefusalNotRetried|337570a060|
|b0756053b9|Count merged tasks consistently in CPU reports.|test_cachecost.Origins and test_cost.CpuOrigin|b0756053b9|
|1bcb9c63d7|Require a sufficient sample in one model and use raw rates.|test_local_shadow.Record|1bcb9c63d7|
|23fac9476d|Keep model verdicts consistent across reports and site.|test_site_build.ProvingBuild|23fac9476d|
|f2a6e27461|Seed one comparison brief with no inherited authority.|test_local_shadow.Seed|f2a6e27461|
|5e0b580162|Require the exact metric command in the approved plan.|test_commitments.Commitments|5e0b580162|
|d6fdffcaae|Show the allowance in briefs and unique holds in cost reports.|test_cost.BuilderBudget|d6fdffcaae|
|b4b8e4666b|Preserve partial work on stopped builder escalation.|test_lanes.Lanes.test_budget_recovery_replans_once_and_keeps_partial_work_until_unblocked|b4b8e4666b|
|8b7e0d99eb|Reject stale, dirty, unrelated and future close records.|test_land_settle.SettleSuiteEvidence|8b7e0d99eb|
|99b70f5e91|Report measured project close rerun CPU for the hour.|test_land_settle.SuiteEvidenceCpu|99b70f5e91|
|711a13a771|Cover two batches with solo verification after failure.|test_check.ReproShapeBatchesWaitingLanes|711a13a771|
|5ecfecd532|Test the contract gate before expensive verification.|test_lanes.BriefHoldsBeforeVerify|5ecfecd532|
|10b9fc658b|Count repeated transcript entries once while retaining distinct attempts.|test_guard_mine|10b9fc658b|
|8faf526bcb|Screen diagnostic text before shortening it.|test_guard_mine|8faf526bcb|
|57bbc029b7|Consult recorded findings before publication.|test_secscan_gate and test_push_scope|57bbc029b7|
|fcd6afe191|Use spare brief bytes for one relevant test class and helpers.|test_lane_brief.CodeBodies|fcd6afe191|
|72201cbe61|Preserve unreadable account usage records.|test_accounts.UsageFile|72201cbe61|
|5a052a957e|Keep coverage and invalidation ahead of worker reuse.|test_run_cache.WarmWorkerPoolAffectedOnly|5a052a957e|
|9763877a05|Limit explicitly selected task spending and autonomy to existing ceilings.|test_knobs_consume|9763877a05|
|424b2ebe09|Isolate operator options from fixture children.|test_run.EnvClassified|424b2ebe09|
|62257f2f8b|Prove shared full checks and later invalidation on a new train.|test_lane_land -k full_check|62257f2f8b|
|a3ba54e8c0|Refuse a clean review on a missing required reader.|test_audit_run.MissingReviewerTool|a3ba54e8c0|
|de38d00120|Group complete briefs under a distinct method limit.|scripts/test_sampo_queue_checks.py|de38d00120|
|7f13c8abb1|Retire stale split estimates after a complete green class.|test_run.TimingHistory|7f13c8abb1|
|5fcf3bc07b|Give benchmark fixtures private locks.|test_selfgate.BenchIsolation|5fcf3bc07b|
|89d216673a|Recover a paid fix cost once and hold unconfirmed spending.|test_lanepilot_fix.SafeRecords and SpendCap|89d216673a|
|63cdba6979|Report local channel readiness without sending anything.|test_hitl_channels|63cdba6979|
|f58976e308|Count notify decisions and acknowledge only a successful terminal read.|test_hitl_digest|f58976e308|
|4cddea5d34|Keep the outer cache root unchanged and isolate only nested runner data.|test_run.ChildEnv and ClosureReuse|4cddea5d34|
|ecb8f6c9f2|Use current module names in proof fixtures.|test_prove.TestOnlyBaseline and test_rename_aliases|ecb8f6c9f2|
|a886a254bd|Index failure causes once, preserving order and plain names.|test_gate_friction.FailureCauses|a886a254bd|
|3ca77a2bfa|Measure quiet lead sessions on an explicit cost request.|test_cost.TurnWasteWalk|3ca77a2bfa|
|f67c11c508|Check full terminal escape removal.|test_cost.TurnWaste|f67c11c508|
|c041bd8de3|Validate new and edited acceptance commands on the active tree.|test_workflowlint|c041bd8de3|
|454c230f42|Show completed journal ticks at deeper stack levels.|test_genesis_levels|454c230f42|
|a25e90d508|Verify ownership after a registered lane directory is replaced.|test_workflowlint|a25e90d508|
|2af342b5ee|Explain saved output, figures and branch comparisons on feature pages.|test_site_features.SiteFeatures|2af342b5ee|
|c9c1e5d003|Limit the new header motion to a single user-enabled pass.|test_site_features.HeroMotion and test_site_hero|c9c1e5d003|
|f885335d3d|Measure cross-process Git reads while keeping hook accounting.|test_hook_read_only_cut|f885335d3d|
|68786eb500|Read bounded train history across malformed and unrelated events.|test_lanes.SpeedStanding|68786eb500|
|36fce44085|Require a confirmed chained recovery record.|test_ledger_chain|36fce44085|
|600c03c1ca|Deduplicate concurrent slowdown reports under lock.|test_lanes.SpeedStanding|600c03c1ca|
|c346cbb976|Retain stage seconds before rounding display minutes.|test_train.SlimGate|c346cbb976|
|6a7afa2186|Record a bounded, screened recovery reason with a verified receipt.|test_ledger_chain|6a7afa2186|
|d6f5b6c41a|Remove the duplicate queue sort and bypass expensive checks on clearly incomplete plans.|CommitmentBatch, PlanGate, FreeFill|d6f5b6c41a|
|96dadb2f97|Bound cap notices and account for workers, planners and held work.|MaxCapRaise, LiveWidth|96dadb2f97|
|237eb761dc|Give grouped requests enough identifying text and keep later asks.|PlanPrefill, FoldedProof|237eb761dc|
|d932f0ad90|Recheck ordered work, prerequisites, functions and ownership when dispatching.|PlanHeads, ParallelStart, StartInLane|d932f0ad90|
|4bddabcca6|Park protected actions in full autonomy and preserve the standard prompt route.|NoMidRunQuestions, Stop, Independent|4bddabcca6|
|120f5bf9f5|Require completed exam controls and unchanged packs.|test_exam_hard_check|120f5bf9f5|
|c0b9f32ab0|Replay admitted hard exams in a disposable sandbox with separate diagnostic records.|test_exam_hard_run, test_exam_hard_grade|c0b9f32ab0|
|9f84571ace|Record local merge timing and distinguish it from publication.|test_land_live_pushed|9f84571ace|
|3646062178|Attribute quick and fallback train times separately.|test_fastmerge, LivePushed|3646062178|
|e736f96a17|Check real CLI reporting for both timestamps and ordering.|test_land_ship.Times|e736f96a17|
|38b6792221|Expose typed org settings with revisions and ten recent audit entries per key.|test_factory_config, SettingsSchema|38b6792221|
|d8575bfeeb|Add browser settings review and undo.|SettingsPage, test_factory_ui.Files|d8575bfeeb|
|31619afe3b|Limit an agent proposal to one assigned request with independent approval.|test_factory_agentapi|31619afe3b|
|6f38b034f6|Show the diff, approval, shortcuts and undo in the console.|AgentConsole|6f38b034f6|
|96d544591a|Recheck membership and token ancestry on writes, including the legacy endpoint.|OrgConfigRoutes|96d544591a|
|b06bce9372|Detect late and loop-carried binding changes in callbacks.|ReboundClosureRead|b06bce9372|
|1d55510cc9|Include fallback attempts in the per-session model limit.|test_callcards.ModelStep and Chain|1d55510cc9|
|f896d7079a|Restore bounded raw text for classification.|test_steward|f896d7079a|
|8ea64da897|Ignore unseen feature buckets in class scoring.|test_steward, test_steward_base|8ea64da897|
|2f7bd150e4|Unwind interrupted batch edits while retaining later third-party changes.|BatchEdit, Sub|2f7bd150e4|
|73439aa082|Preview and apply tracked replacements against a digest and current authority.|SweepManifest, test_left_out|73439aa082|
|b1819460fb|Preview lane groups with dependency and lease overlaps.|BatchLanePlan, BatchDependencies|b1819460fb|
|1cf27ee6cf|Measure brief, landing and merged closure separately in throwaway repositories.|bench_pipeline, six landed files per sample|1cf27ee6cf|
|597901963d|Refuse stage regressions in the explicit pipeline comparison.|PipelineRatchet, three sampled runs per revision|597901963d|
|cf6c7cd9cb|Use one consent reader for local workers and plugins and reject malformed lists.|ConsentReaders, Overridden|cf6c7cd9cb|
|5ab681d04b|Identify the mod Board feed and enforce the station map renderer boundary.|ReadmeNamesNoPicture, BoardPane|5ab681d04b|
|d0d79cfb4c|Allocate diagram buffers only when needed and release them on return to shared images.|KitViews, test_board, Page|d0d79cfb4c|
|03b31491f9|Detect asynchronous duplicate tests and retain inherited exclusions across generations.|SuiteHygiene, DraftedCloseLines, StuckRevert, StartInLane|03b31491f9|
|736cc0b1ab|Check consecutive bookkeeping operations and protected actions at the final decision.|T8614LaneBookkeeping|736cc0b1ab|
|06fff72704|Check writer decisions when protected state is relocated.|ConfinedWriters, ConfinedStateDecisions|06fff72704|
|d308bd3057|Persist a single-line recovery diagnosis before comparing repeated polls or capping attempts.|DeadEndResume, ParkedResumeCap|d308bd3057|
|af9509c1a5|Keep the existing prefetch audit declaration with the callback that performs the check.|PushHold, PrefetchHolds|af9509c1a5|
|c111eca871|Register the proposal module with the organization settings that mount it.|HarnessParity, test_factory_agentapi|c111eca871|
|bed9b9d284|Allow one attempt per retryable request per drain.|test_card_authoring, Grow|bed9b9d284|
|ca8ffeaebc|Retain the full request identity when clipping prompts.|test_card_authoring, Author|ca8ffeaebc|
|261c32080a|Name both the card and its folder in backtest lookup failures.|test_backtest, CardHand|261c32080a|
|55c1646cce|Filter retired and invalid chains from suggestions using the shared loader.|CardHand, test_backtest|55c1646cce|
|6286953c06|Keep replacement suggestions to a single supported command.|CardHand|6286953c06|
|767e2e4d59|Check six file substitutions in the compact hook.|test_compact|767e2e4d59|
|da1de62142|Verify that a spaced synthetic credential reaches neither errors nor stored turns.|TurnWaste|da1de62142|
|706a87f2b0|Keep wait progress for the same pending record when the lock is temporarily busy.|PmYieldBound|706a87f2b0|
|88ec66126b|Reject malformed file counts when building training labels.|test_steward_labels|88ec66126b|
|0b7677eb36|Exclude automatically batched and explicitly denied moves from duplicate labels.|test_steward_labels|0b7677eb36|
|b51e28f19f|Attribute skipped audits to selected lenses.|test_steward_labels|b51e28f19f|
|6a0ce9160b|Capture an explicit sequence of tagged small or medium tasks with individual checks.|test_intake_split, CaptureAndIntake|6a0ce9160b|
|061d99188c|Require verified closes before progressing through a local Smith sequence.|test_smith_tier|061d99188c|
|5e9a7d8b42|Test the night CLI with a disposable model configuration.|LouhiModels|5e9a7d8b42|
|abda5d4f12|Reject failed and incomplete timing samples and stop once the companion exits.|StageEvidence, StageJudge|abda5d4f12|
|2e7a747242|Add a bounded opt-in load benchmark with a wall time threshold.|LoadedBench|2e7a747242|
|4500257b86|Stop probing after eight candidate paths and skip reads for suppressed outlines.|PromptOutline|4500257b86|
|e4fa0d98f9|Bind a large task close to a stable attached branch in the main checkout.|test_big_close|e4fa0d98f9|
|c9def88d98|Validate release note choices before checks and recheck under the merge locks.|test_big_close, test_big_land.Close|c9def88d98|
|f7d0733d39|Refuse a withdrawn staged note on retry after an interrupted merge.|test_big_close.Resume|f7d0733d39|
|92c5da5916|Explain default changelog selection and deliberate omission.|test_big_close.Refuses|92c5da5916|
|5df8cfecbd|Count paid attempts serially and require valid UI example results.|test_ui_examples, test_small_cards.Examples|5df8cfecbd|
|0264e603f6|Reject ambiguous, nonfinite or malformed slot replies.|test_art_fill|0264e603f6|
|6595487326|Bind trial fills to bundled schemas, normal render checks and session limits.|test_art_fill, test_art_card_pair.Schema|6595487326|
|70ebbaebea|Reuse the reconciled queue in the full state report and include compact fold counts.|FoldCounts, test_batch.Batch|70ebbaebea|
|fe08949aa8|Count work held by a batch once and refuse conflicting moves.|test_fold_apply, test_fold_propose, test_measure_fold|fe08949aa8|
|c454a6d5c2|Index requested stems once while preserving closest completion ranking.|NearestDone, HoldoutManifest, test_moons_ground|c454a6d5c2|
|fb576cff6d|Bind already-built decisions to a current request, valid citation and reviewed content.|test_fold_check, test_fold_apply, test_fold_whole|fb576cff6d|
|4d27705a1c|Identify shared branch tips before making closure recommendations.|test_sampo_lanes|4d27705a1c|
|ce2dc031f8|Show stale approvals in the next review sample.|test_measure_fold, test_fold_apply|ce2dc031f8|
|43b0480f5a|Require current proof across automatic intake groups. Settle or release intake groups before reverting.|IntakeAutoBatch, BatchTasksPerWorker|43b0480f5a|
|e7277b27ae|Check exact test names directly during planning.|NoSuchTest, VerifyFreshLane, test_run.Args|e7277b27ae|
|9c50aa5a0f|Stop incomplete reviewer searches from reporting success.|AuditReviewerSearchFallback, DebuggerReconSearchFallback|9c50aa5a0f|
|fab7c4dd77|Recheck remaining time after reserving a model retry.|LocalAuditDeadline, ModelStep|fab7c4dd77|
|231bd38950|Record local art check failures and optionally review them offline.|test_art_cards, test_art_fill|231bd38950|
|9c94b8b661|Compare follow-ups across reviewed task groups without waiving review.|ZeroReview, ShadowAgreement|9c94b8b661|
|e8edb744f8|Include parent quotas in pipeline CPU status.|PipelineScope, Lifted|e8edb744f8|
|6d05ba252e|Exclude temporary handoffs from automatic standing rule expansion.|test_steer, HeadlessNoIntake|6d05ba252e|
|bdbfb3301a|Ignore an exact repeated criterion addition while holding the task lock.|CaptureAndIntake|bdbfb3301a|
|72f1a4f599|Show repeated acceptance text once with every original proof number.|SizeCap, AlreadyTrue|72f1a4f599|
|d16a5a9bfc|Check merged task audits against the surviving work after checkout cleanup.|test_land_merged|d16a5a9bfc|
|826ceb382e|let lane scope acquisition check ownership after lease cleanup faults.|test_leases|826ceb382e|
|34eba2f979|Bound holdout manifest lock waits and never publish an unlocked update.|test_recall|34eba2f979|
|908ab0d8e0|Treat redirected or malformed holdout manifests as unreadable and preserve them.|test_recall|908ab0d8e0|
|206d1489cb|Verify exact pilot options across roles and distinguish argv tests from live client behavior.|test_pilotsig|206d1489cb|
|ccad591107|Keep checked Python ranges when imports or decorators exceed the outline budget.|test_callcards test_card_substitution|ccad591107|
|594468cc44|Count stack card reads and injections by focused task and guide builders to the scoped checks.|test_edit_cards test_library|594468cc44|
|17fec3df1b|Keep stale or duplicate stack card matches from starving both edit notes.|test_edit_cards|17fec3df1b|
|de77babbf9|Yield close slots after three identical stale or negative reviews and skip blocked scratch checks.|test_land_merged|de77babbf9|
|db25ecdfba|canonicalize pilot IDs before deduplication and detached launch.|test_lanepilot test_pilotsig|db25ecdfba|
|e9b46b85e3|respect hand and sweep review locks before spending a pilot slot.|test_lanepilot test_pilotsig|e9b46b85e3|
|f4a97c4ca5|Reject malformed example contracts before checks and size tiebreaks.|test_cli|f4a97c4ca5|
|548c9e4bdb|Refuse incomplete or contradictory distinguishing race evidence before pick.|test_lanes|548c9e4bdb|
|14662467e1|Apply adaptive builder floors to medium security and performance work.|test_serve|14662467e1|
|60a6335d35|Exercise lock contention and three-strike replanning against one recovery ledger.|test_scheduler_flow|60a6335d35|
|69de24cad0|scope Stop job waits to their owning session participant.|test_drive_wait_requeue|69de24cad0|
|67c90fd1bd|keep checks in the foreground through the final agent report.|test_builder|67c90fd1bd|
|47a75de5ef|flag a running builder after twenty minutes without a project event.|test_self_aware|47a75de5ef|
|0b2d3ab5a7|remember launcher at startup and honor cancellation during cache and memory lock waits.|test_run_orphan|0b2d3ab5a7|
|add86a6c32|identify systemd-parented Sampo test runners and their observed slot counts.|test_doctor|add86a6c32|
|1fcaa64869|Keep optional shadow comparisons out of child test environments.|test_run|1fcaa64869|
|424e25480e|Record backend outcomes once after response validation.|test_models|424e25480e|
|c09df74366|Require restored modules and positive test counts for shadow verdicts.|test_local_shadow|c09df74366|
|05e0430937|Opt into measured M and L shadows and recover explicit verification selectors.|test_local_shadow|05e0430937|
|df2fe19d3f|Follow swept inbox joins and hold ambiguous or missing replacements.|test_blocked_review|df2fe19d3f|
|f01ee066b3|Repoint explicit fold handoffs on drop and sweep stale links under lock.|test_blocked_review|f01ee066b3|
|1a632e6896|Report an unconfirmed promotion or rollback ledger without editing the pin.|test_control|1a632e6896|
|73aaf31bda|Give each overdue request its own options and keyed verdict in a shared call.|test_inbox_flow|73aaf31bda|
|20edadd77d|Rebuild shared inbox views once per answered group.|test_inbox_flow|20edadd77d|
|7da5e1233f|Isolate pending command fixes and delivered hints by agent in shared sessions.|test_fixes|7da5e1233f|
|45af30c0c7|Leave non-marker entries in place during killed-hook recovery.|test_turns_lost|45af30c0c7|
|f0333c9575|Filter child jobs in headless waits and recognize subagent transcripts.|test_drive_wait_requeue|f0333c9575|
|c898d7a6af|Name grant and question waits in the big task stop report.|test_big_turn|c898d7a6af|
|14c2d9bcbb|Measure serial and parallel workers in milliseconds before session accounting.|test_serve test_sampo_flow|14c2d9bcbb|
|76d3f1917a|Surface the selected discovery traceback before filtering synthetic tests.|test_run|76d3f1917a|
|d425d88929|Isolate class Git targets and fail on a new HOME repository marker.|test_run|d425d88929|
|4ba976750c|Distinguish child timing messages from actual runner stops.|test_run|4ba976750c|
|f74e84d6a3|Isolate profiler markers in hook parity checks and check source pins without Cargo.|test_fast_equiv|f74e84d6a3|
|eac79b8dd6|Keep pilot result formatting available after adding shadow summaries.|test_lanepilot|eac79b8dd6|
|18c761302d|Share fresh merge scans in dry pilot sweeps and leave orphan repairs and receipts untouched.|test_lanepilot|18c761302d|
|bcb0df86d4|Confirm current focus before recopying a builder brief and report missing files.|test_brief_path|bcb0df86d4|
|f24c964cbc|Verify the exact startup base and absence of a manual launch in the shorter builder contract.|test_lanes|f24c964cbc|
|20654bcdfb|Retain explicit worktree guidance alongside the verified builder base.|test_lanes|20654bcdfb|
|1038e9cc57|Check both train timing and per-lane events after a local landing.|test_lanes test_train|1038e9cc57|
|8671381ebc|Supply the empty close list in the nonblocking ship regression.|test_train|8671381ebc|
|b6b8ea6ca4|Enforce strict source screening and refusals for unreadable private terms.|test_lanes test_private_terms|b6b8ea6ca4|
|daf2776e55|Distinguish a refused review feedback recovery in lane listings and bulk recovery.|test_recover_cause|daf2776e55|
|36d2624226|Escalate spent pilot tips once on the original task without reviving closed work.|test_lanepilot test_train|36d2624226|
|40f014bb89|Keep lane and pilot prompts out of broad scope and skill discovery nudges.|test_hooks|40f014bb89|
|9f69f5dd97|Keep the profile headline alongside the automation warning when core room permits.|test_cost|9f69f5dd97|
|ed5ab53af0|Document the checked visuals pipeline in the command map.|test_doctor|ed5ab53af0|
|c408725226|Keep panel and README skills within 2600 bytes with visuals first.|test_docs, test_custompanels|c408725226|
|3f53240437|Bound the fork request deadline and only retry before delivery.|test_cli_speed|3f53240437|
|fcbbe2b444|Keep verified scratch Git reads out of unrelated class cache keys.|test_run_cache|fcbbe2b444|
|99d9bf2c42|Refuse edits when panel definitions cannot be locked.|test_custompanels|99d9bf2c42|
|a1a36ab55a|Renew expired test receipts and reject future-dated proof.|test_cli test_hooks|a1a36ab55a|
|2f0de48a78|Separate inherited merge paths from step evidence while preserving the complete scope diff.|test_landed_view_siblings|2f0de48a78|
|5b2e1a8cd1|Read committed trunk evidence when evaluating a linked lane close.|test_landed_view_siblings|5b2e1a8cd1|

For a factory rollback, restore the reviewed source and its record together on a repair branch. Revert changes in reverse dependency order and verify the resulting source ID against the review. Re-review any unmatched tree, run the factory tests in GAPS.md and obtain owner approval before a protected merge. A source rollback cannot recover key material. This work used fixture keys only.

Apply git revert to ordinary revisions, or git revert -m 1 to indicated merges, on a new branch. Run the relevant suites and integrate only after checks. The [seven-day replay](docs/PIPELINE.md#stage-replay-through-december-15-at-0400-utc) found 3,236 retries at close and 1,346 at review. These counts include changed work. The timed selections overlap and use two test workers. The full run at 3b1155af41 remains a separate historical measurement.

## RAM, local inference and delivery update

**The PC recovered about 16 GiB of available memory.** Suspended processes retained 17.7 GiB of private RAM and RAM-backed /tmp occupied another 17 GiB. After retiring 13 stale test runs and eight detached return pilots including their children, paused private memory fell to 6.4 GiB. Moving unused Sampo copies to disk reduced /tmp use to 11 GiB. Host availability went from roughly 7.7 GiB to 23–24 GiB after unloading the models. The remaining 235 processes are suspended. Eighteen exited children wait for their parents to reap them. The 5.7 GiB private recovery archive and interrupted-check recovery steps are in DECISIONS.md and GAPS.md. No managed repository, live queue status or personal history was changed.

**The parallel trial verified 500/500 fixtures in 616.081 seconds** at 9d5b32855f, width two, zero retries, stalls or unproved completions. Twenty disposable batches ran unattended. The earlier serial trial took 396.357 seconds. Parallelism added 55% to elapsed time on this cheap synthetic workload. The ledger samples, including incomplete final-event coverage, are in [PIPELINE.md](docs/PIPELINE.md). These are scripted commits on temporary repositories. They cannot establish a production rate. The live comparison under What we measured remains the last production evidence.

**Local coding quality remains the limiting factor in the small experiment.** Four local models attempted four repairs three ways. Plain prompts solved 3/16, adding the contract solved 5/16, and the contract plus one failing example and tighter output instructions solved 6/16. Tokens per passing function fell 22% from 1,216 to 950 between the first and last conditions, with 56% more tokens spent overall. Basalt solved 5/12 across conditions, Qwen 9B 4/12, Gemma 12B 3/12 and Qwen 4B 2/12. All missed the parser repair. See [the complete measurements and limitations](docs/LOCAL_EVAL.md). No paid or frontier comparison, no production routing change, and no claim about general intelligence.

**Verification memory fell 82.5% per extraction.** I extracted plugin from the same 9d5b32855f tree in three fresh Python processes per version. The median peak RSS fell from 143,720 KiB to 25,136 KiB. Median elapsed time was 0.275 and 0.260 seconds. All 3,818 paths, modes and contents matched by digest. The gate now rejects truncated data. The footprint measurement excludes Git and disk cache.

### Checks and rollback for this update

Revert on a new branch in reverse order and repeat the corresponding checks. These selections overlap. The historical full run at 3b1155af41 predates these patches and cannot qualify them.

|Revisions|What the change does|Check|
|---|---|---|
|9aa8d63260, 6cf80d9d67|Use locked disk scratch and bounded Git blob reads|167 self-gate and scratch tests passed|
|9fb0e44857, 549b4acc4e|Identify exited children separately and expose private memory in `scripts/sampo_paused.py --memory`|3 pause tests and a 235/235 process census|
|c0c4e393f7|Isolate proof copies and remove redundant global prunes|40 proof and hunk tests passed|
|80af0e1f4b, 59565cea9f|Isolate local model scoring and preserve every outcome|34 script checks including 4 evaluator tests|
|b206277c63, 803af58d96, f71c2d7ac2|Bound malformed timing samples, disable the alternate-route million-token assumption, require explicit pricing exemption|86 deadline, child, planning and route checks passed|
|a88068abb4, 50b8677e16, 137493eccc|Skip expired checkouts, show failing test names, handle timeout without project state|73 briefing, deadline and follow-up tests passed after correcting the stale deadline fixture|
|605b329141|Strip the pricing exemption from test processes|EnvClassified and ChildEnv|

The repository-wide structural selection passed all 349 tests in 130.4 seconds in a disposable clone at 605b329141. The first run in a private user namespace failed installer ownership assumptions and identified the missing price-switch registration. The installer check passed with ordinary host ownership and unchanged production rules. The separate historical full suite had completed 606 of 4,807 classes by 04:06 UTC.

The next three milestones are full verification and backlog reconciliation, a blinded model and cost comparison on real Sampo repairs, and 24-hour delivery trials. The restart hold still applies. The target remains at least 500 distinct verified production tasks per day.

## Parallel delivery and verification, December 15 UTC

**A committed repair could never reach the merge worker through the pool itself.** The pool waited for done while the closer waited for the merge. Three simulated workers committed their changes, exited successfully and delivered zero tasks. After the fix, all three reached review, landing, proof and delivery. On Sampo's configured integration branch the existing train still owns the merge. The direct trial exercised separate temporary repositories. No task in the live queue was marked done.

|Test or local measure|Before|After|
|---|---:|---:|
|Verified deliveries in the three-task parallel trial|0|3|
|Calls after an interrupted two-merge batch and immediate restart|5|1|
|Extra checks on an identical, eligible whole proof|2|0|
|Invalid strict release proofs accepted|7 of 7|0 of 7|
|Repeated deterministic setup errors per task|3|1|
|Parallel worker test class under run.py|481 s|140 s, down 71%|

A separate comparison verified 32 of 32 scripted tasks at worker limits one through four. Eight tasks took 8.723, 11.263, 11.507 and 11.436 seconds respectively, including setup. The serial trial avoids worktree creation and review handoffs. The trial used no model and establishes no production speedup. At two real workers the 500/day target still allows only 345.6 worker-seconds per verified task including rework.

The [full workflow analysis](docs/PIPELINE.md#a-committed-fix-could-miss-the-integration-queue) describes the 16 historical task IDs with time-matched unlanded notes, the separate role of the pilot and the limits of the logs. Smaller models have to recover from lost intent and missing error evidence while the surrounding system can discard even a correct change. Improving those inputs and handoffs removes measurable sources of rework. There is no matched evidence yet of parity with a frontier model or a reduction in production model spend.

The before and after live measurements under **What we measured** remain unchanged. One real baseline day yielded 10 verified tasks, 11 stalled tasks and 54 readmissions. At the held snapshot 1,303 postmerge records remain pending and one says running. The status tool now includes probe_holds. Never infer delivery from the age, disappearance or reassignment of a pending worker.

## Delivery integrity update, December 15 UTC

**The baseline is 10 verified tasks per day. The 500/day target remains unproven.** No live restart or paid model comparison occurred. The 24 selected jobs improved from 18 failing cases in 222 tests to **224 passing tests**. Wall time fell from 430.0 to 157.0 seconds, a 63.5% reduction. CPU rose from 280.1 to 298.0 seconds, up 6.4%. Much of the time saved came from ending fixture waits when a worker had exited. The selection does not measure production task speed. The separate fresh CLI trial at 76e503aa53 checked 50 of 50 scripted Sampo repairs in 39.706 seconds with zero stalls, retries or false closes.

The train could give delivery credit for work still waiting to land, then ask for an impossible commit. It now separates verified work from delivery. A preflight checks the configured build branch before spending on drafts or tests. The close requires the task's own standing merge, green postmerge record, full strict coverage and ordinary task checks. The read-only inventory found 25 verifying tasks with stale commit markers. Thirteen had a matching merge still awaiting verification. Twelve lacked a matching merge. No marker, brief, lane, task assignment or inbox item was retroactively changed.

A read-only replay of those 25 tasks exposed a hot path in the branch check. It took 17.259 seconds, of which 16.954 went to discovering the default branch through the general command runner. The shared Git helper reduced the same check to **0.319 and 0.273 seconds**, at least 54 times faster in this replay. Both runs kept all 25 open for the same reasons. The timing excludes loading the index and running actual verification. It is a local measurement on the suspended host.

Smith now rejects weak promised proofs under strict mode, including one beside a passing criterion and a timeout presented as a failing regression. Both counterexamples reached closed previously. A valid proof still passes. The verifier no longer accepts interrupted checks or loses named failures when output is clipped. Seven identical failed close reviews in a test produced three recorded refusals and one escalation, with zero project-history scans. All 12 offline evaluation cases rejected the known bug, preserved the adjacent behavior and accepted the reviewed fix.

Two regressions from my previous edits surfaced in broader tests. The parity report lost tier information, and the file map omitted a command. Both have been corrected. I also regenerated five evaluation prompts after a separate check found they embedded the old operating rules. The first joint rerun then failed a disk guard because my temporary clones were sharing limited space. After releasing those private clones the same guard and all 24 jobs passed. No production performance improvement, model ranking or dollar saving can be inferred from these checks. The unchanged live numbers, including latency, errors and retries, are under **What we measured** and in [BASELINE.md](docs/BASELINE.md).

## Verification follow-up, December 15 UTC

The retained test sample included **935 unsuccessful invocations out of 2,390**. They accounted for **76.90% of test CPU time**. Some caught real defects. The runner now respects a single deadline, avoids expired work and reports admission, thread waits, failed jobs and unstarted jobs. Two inventory checks each used about 84% less peak memory. All 226 cases in the final inherited-check selection and 132 cases in the expanded selection passed in separate fresh checkouts. The live queue remains held.

On a separate Smith path, a passing check could trigger another model edit when Sampo failed to record the result. All nine archived checks from November 23 at 00:00 UTC to the cutoff hit the project lock error. The corrected fixture persisted the initial failure and subsequent pass with **zero unnecessary repairs**. There is no evidence that simply substituting a larger model would fix a recorder failure. See [the evidence and limits](docs/PIPELINE.md#when-the-check-passes-but-the-recorder-fails).

The next three milestones are a clean full verification with backlog settlement, a matched model and cost evaluation, then sustained unattended throughput at measured widths. [ROADMAP.md](docs/ROADMAP.md) specifies their acceptance checks. The latest scripted smoke run at 4c8114b04c passed 25 of 25 in 20.391 seconds with zero retries or stalls. Real post-restart daily throughput and cost are unknown.

## What the serial run establishes

The serial CLI processed **500 scripted Sampo fixtures in 396.357 seconds** at f5640277b2. The test used twenty fresh repositories of 25 tasks apiece. Each worker demonstrated a failing check, committed its fix and reran the check through strict finish. The harness checked the resulting files in HEAD. All 500 passed the ordered audit with zero retries, stalls or unresolved launches. There was no paid inference or live backlog credit. A model writing new code, waiting on shared slots and landing alongside other workers remains unmeasured.

The original day had **10 verified deliveries**. None came from the 92 IDs launched in that window. Only one of those 92 had a done result there. The 121 worker sessions consumed 5,503.4 cumulative minutes. Half lasted roughly an hour. At the same mean occupancy, two fully occupied slots could finish about 63 sessions per day before retries or review. A perfect one-attempt success rate would still require a 7.9-fold reduction in that mean to reach 500/day at width two.

An earlier maintenance check found 393 suspended processes, one gone. Before RAM recovery, adding two Sampo display helpers brought this to 395 suspended and one gone. See the update above for the current counts. A separate delayed helper had started the T-14357 pilot during the pause. I stopped that tree and the keeper chain, extended the pause snapshot and added a check for independently launched work. The ledger showed no new task_done after 23:55 UTC. The live queue remains at 1,531 planned and 1,577 captured, with 1,303 pending post-merge records and one running record. The hold preserves memory and locks. See [recovery notes](GAPS.md).

## Pipeline follow-up

The [pipeline report](docs/PIPELINE.md) traces intake, execution, review, escalation and delivery across 21 days. Of 2,719 ordinary routing decisions, 2,707 chose Haiku. Of 895 task IDs first launched on that route, 464 relaunched, 539 hit a gate refusal and 291 had an observed landing. Of 402 with a review verdict, 357 received a request for changes. This is a selected sample. There is no fair comparison with a frontier model on the same tasks or evidence that one engine alone caused the defects.

* The headless queue skipped the existing escalation rule. The model parity report depended on a different event stream and shipped units. Sampo now records launches and rework, applies the review policy on the queue, and keeps the existing overrides. A local replay links 305 escalation rows to their next outcomes.
* The planner now sees bounded requirements, the worker gets a full criteria lookup when its preview cuts off, and recovery prioritizes blocking issues. A candidate list capped at 240 lost coverage and was discarded. The revised grouped format preserved the original choices. On 608 replayed tasks, file-list text fell **34.7%** and complete coverage of the edited paths rose from **393 to 467 tasks**. Input characters measure only this part of a prompt. No live token or spend reduction has been demonstrated.
* An unchanged planner failure now stops after three refusals. Three retries on the same backend used three distinct prompts in each of the planning and building fixtures, up from one. A large prompt to a child that never reads now reaches its one-second timeout. An early child exit no longer aborts a healthy sibling.
* No-op checks and an unrelated passing host test no longer prove batch members or manually folded work in strict mode. Historical full-suite reuse requires compatible provenance. Two verifier races that produced false green outcomes were reproduced and fixed. Coverage of 24 synthetic merges rebuilt the derived board once instead of 24 times. Median elapsed time over three small trials fell from 482 to 464 ms. Actual backlog clearance remains unmeasured.
* Additional Sampo work addressed T-12809, T-14481, T-11883, T-11576 and the paid-review logging part of T-13949. These are code and test results. No active lane, queue status or inbox item was overwritten to claim credit. The remaining queue has not been completed. Claude and Sampo remain paused.

## What we measured

The first column covers the 24 hours ending Dec 14 at 23:30 UTC. The second covers 23:44:14–23:54:18 UTC after initial file deployment, while the previous runner was still scanning old lanes. The workload and durations differ. No valid post-restart day exists. [Baseline](docs/BASELINE.md) defines the measures and [diagnosis](docs/DIAGNOSIS.md) identifies the sources.

|Measure|Before|Deployment observation|
|---|---:|---:|
|Unique delivered tasks with ordered proof|10/day|0 in 604 seconds, daily rate unknown|
|Done IDs / unique close attempts|37 / 85|0 / 0|
|Step p50 / p95 in ms|111 / 96,773|454 / 28,446|
|Project tokens per done ID|7,097,751|Undefined, 12,275 tokens with no completions|
|Project tokens per verified delivery|26,261,679|Undefined|
|Explicit timed step errors|294 / 38,769 (0.76%)|1 / 303 (0.33%)|
|Readmissions / session outcomes|54 / 121 (44.6%)|0 / 0, undefined|
|Distinct stalled tasks|11|0|

Median step latency worsened during deployment. Tail latency fell, but this short sample cannot establish a scheduler effect. Recorded charges of $20.812 omit 74 unpriced rows. Cache reads were 94.6% of reported tokens. Task labels cover 261,330,427 of 262,616,792 reported tokens. Historical session attribution is missing.

## Controlled results

* Reading ancestry for the 1,303 pending Sampo merges went from 1,303 Git processes in 1.939 seconds to one in 0.020 and 0.018 seconds. Every answer matched. This times only ancestry, excluding revert detection, test execution and record writes.
* In 1,000 passes over 100 queued candidates with discovery and writes stubbed, false recovery debits fell from 100,000 to zero. Queue p50/p95 fell from 17.403/22.222 to 12.293/16.041 microseconds. This isolates scheduler bookkeeping.
* Alternating old and new inspection order on 16 Sampo lanes gave identical retain decisions. Median inspection fell from 157.94 to 99.17 ms (37% faster by elapsed time). Total fell from 2.369 to 1.470 seconds.
* Eight simultaneous pilot groups had each launched four children. At saturation the new limit is one child per group. CPU pressure fell from 95.56% to below 1% after suspension. This reflects the pause. Sustained performance at width two remains unmeasured.
* Regression checks cover zero debit on queueing, unchanged park suppression, CPU and inode pressure, escalation after three failures across handoff and fresh contract checks. Additional checks cover inherited locks, context and routing, stale PID rejection, zero-test output, reverting deliveries, unreadable history and competing verifier claims.

## Queue and status

Run `python3 scripts/sampo_flow.py --steps --trees --tests` from this checkout for today's UTC counts, live assignments and suspension flags, recent lands and current backlog. Supply explicit UTC bounds to replay the ledger. Queue and PID snapshots always refer to the present. Use `python3 scripts/sampo_paused.py` for read-only maintenance status.

The intake snapshot has 1,531 planned and 1,577 captured items. Of these, 1,173 already belong to batches, 514 have lanes, 65 have open dependencies, 928 lack scope and 428 have scope. Eleven title groups overlap. No bulk closures were made. Work addressed T-14425, T-13922 and T-7817 in code. Active workers retain ownership of T-14399, T-14438 and T-14439. The queue still requires reconciliation. The pause preserves RAM and locks and can expire deadlines. See [operational gaps](GAPS.md).

## Rollback

Start a new branch from foreman/build. Revert the affected commits in the order shown within each row using git revert. For a complete rollback start with the newest row and work down, resolving dependencies against the original 244425adf7. Run the associated tests before merging. Do not restore historical queue files. Local opt-ins and pause handling are separate and described in [decisions](DECISIONS.md).

|Change|Commits to revert|Checks|
|---|---|---|
|Revert distribution, batched ancestry, intake fixtures|65664bb452, 4cd06f2fcc, a69f07ddd2, b5b5aab38c|test_pm_reopen, test_pm_cover_once, test_discovered_fold, script tests|
|Host delivery and strict proof|d476997517, bb0cd86a60|test_batch, test_discovered_fold, test_scheduler_flow|
|Session usage, tree census, revert accounting|6611894e98, 073bf22fed, 4f5f8ddc95|test_cost.ChildUsage and script tests|
|Git history and concurrent verification|4622e10f05, ec83c7b038, ee0909bd53, 40bd68eee4|test_pm_reopen|
|PID fixture, paused status, lock lifetime, pause helper, deterministic retry fixture|dd5f0d7953, 321cbbdca5, 5335ca15cc, 61e78f627f, 54fec495c5|ReexecHandoff, HeldReadmit and script tests|
|CPU guidance and watcher, backlog, worker exit|3d1b4e6235, af9f9d21f9, 8d52a0a1cf, 87397c7539|test_cpu.App, test_scheduler_flow and script tests|
|Replay limits, close destination, delivery audit and workers|9c610ce594, 1eae83dd7c, cc915eb51b, ae2b97118d|test_selfgate replay cases and script tests|
|Lane scans, adoption, spend and status|ceeb51a365, 5958a31cc7, 02f210abc0, 8916d7e439, ace69f3202|ReexecHandoff, ReexecDrain, script tests|
|Model selection, strict proof and contracts|625e5a0ec9, 5bafc66efd, baec6955fb|RunRoute, test_scheduler_flow|
|Escalation, width, discovery, charging|436ee126e5, 3d6a3656c9, 92d6aa0093, c19df0788f, 5429dc29db, 0a5481f1b4|HeldReadmit, LiveWidth, test_scheduler_flow|

### Pipeline rollback

Use the newest applicable change first. Each group lists its commits in reverse order. Revert on a branch and run the named checks. Configuration switches are documented in DECISIONS.md.

|Change|Commits to revert|Checks|
|---|---|---|
|Path display and manual completion evidence|3c5ced28cb, 1b8f956c00|LeftOut, PlanHeads, RoundFiveWorkflow, DeliveryProof|
|Escalation report, paid results and retry keys|0442c9e24f, 4e5a0a66ae, 73b2d157cc|test_sampo_pipeline, Unparsed, FlushBusyLedger, ExceptionRetryKey|
|Corrected lane return and changed retry inputs|333b3043ae, f1278ba64a|StampRetry, EscalateSameModel, PlanWorkers, Starve|
|Verification ownership and historical proof|e1858b222a, 8c16d2e846|PmShipCovers, StaleSupersede, PostMergeProof, test_pm_reopen|
|Replay, file selection and brief summary|883d8fcab0, d1c9e95a94, 9e65d6b017|script tests, PlanHeads, test_scheduler_flow|
|Strict batch linkage and test repairs|e1f79fa97e, 59a865795d, d2416caf02|DeliveryProof, test_batch, test_reaper, LaunchSites|
|Plan refusals and child input|d5a5dbba6f, d62d01117b|PlanHeads, PlanWorkers, test_clean_helpers, test_child_launch|
|Launch reporting and routing|f6bd8805d2, 7f2d401be5, ad01fcf2ea|Parity, ParityVerb, RunRoute, HaikuDefault|
|Review handoff and board publication|8dcbc7e3fe, fa648b6331, 6aa54684f3|ResumeCauseChanges, test_reviewer_findings, test_pm_reopen|

## Next three milestones

1. Validate descendant coverage across the 873 records invalidated by reverts and measure time to clear them. The tree census found only 21 extra records among 1,303 pending. Do not assume all 21 are reusable.
2. Measure session attribution and shrink repeated context. Require 95% coverage and 30% lower usage per verified delivery at the same quality.
3. After the hold, validate recovery, compare widths and run an unattended 24-hour soak. At two slots, 500/day requires a verified outcome every 5.76 minutes per slot at perfect utilization. That is a 50-fold increase from the audited day. See [roadmap](docs/ROADMAP.md).

## Validation boundaries

The scheduler and recovery selection passed 143 tests. The final batch, discovery, lane, intake, scheduler and usage selection passed 122. Post-merge reopening and coverage passed 33 and four respectively. Twelve status and pause tests passed. Selections overlap. These are targeted suites. A combined run had reloaded during a module edit and lost its test import path. Stable reruns used separate interpreters.

A further simulation carried 5,000 refused tasks through four JSON handoffs. Each got two readmissions and one escalation. None received a fourth attempt. This exercises scheduler state without running Claude. It cannot measure unattended delivery, model quality or sustained load. Full cost attribution, exhaustive classification of unstructured errors, semantic context relevance and real hardware saturation remain open.

The pipeline follow-up passed 143 scheduler and planning checks, 113 review and retry checks, 92 model and handoff checks, and 15 read-only reporting checks. The launcher selection ran 108 with one environment-specific skip. The skipped case passed separately using the system temporary directory. Verification selections passed 67 and 83, with overlap. Batch and discovery passed 103 before the manual folding follow-up, whose nine focused checks passed. Repository structure and path display passed 24. T-12809's own test selector ran three tests through plugin/tests/run.py with stubbed workers.

These are targeted selections with overlapping cases. No full-repository or live inference claim is made. A first post-merge command timed out using shared runtime slots and passed with a private runtime. A review run reloaded while code was changing and lost the import path. Its stable repeat passed. The first shape scan flagged missing sparse checkout inputs and a sliced display. The final scan used the tracked Sampo fixtures and the explicit whole-list partition. The test harness still emits some resource and deprecation warnings.

## Additional measurements and rollback

* Revert checks for 1,303 pending records took 26.123 seconds individually and 0.091 seconds in one bounded scan with HEAD checks, about 288 times faster for this substep. All answers agreed. A cold review checkpoint took 1.047 seconds. Warm lookups took 0.992 ms median and retained 3,753 IDs. A 5,000-row tail took 5.39 ms and retained 32. The old lookback missed 439 potential escalation decisions in the 21-day replay. Additional rescues may cost more.
* On 47 worker briefs the new handoff raised literal scope-path coverage from 24 to 192 of 198 entries, adding 410 characters at the median. A planner no longer starts work on four obsolete inputs in the regression suite. One scope preparation now lists the tracked files once instead of twice. The handoff and usage study in [PIPELINE.md](docs/PIPELINE.md) details the sampling limits.
* The original day had 68 builder rows without usage and 152,696,334 tokens on a separate review stream. The project cost report missed these reviews. Usage recovery agreed with 51 of 53 complete envelopes. Historical cost remains incomplete. A timeout estimate now reduces available budget without increasing reported spend. A serial receipt with 266 weighted tokens used to produce zero in the session summary. It now reports 266.
* The extended tool inventory groups 746 negative observations. Exit 143 alone consumed 44,759.731 cumulative seconds. The dashboard now tracks serial launches and all observed exits, including failed attempts before failover. Historical session stop reasons cannot be reconstructed from the ledger alone.
* Strict mode reproduced and fixed three separate false closes in CurrentWorkerProof. The failing cases used a changed tree with a new self-audit, a failed check piped into tail and a legacy empty pass. The historical repair evaluator also reproduced all eight pre-fix assertion failures with the paired adjacent check still passing, and passed both tests on each reference fix.

### Further rollback on a repair branch

Revert the listed commits from left to right within a row. Dependent later changes should be reverted before earlier ones. The local checkpoint and extra event fields need no deletion. Reverting a proof fix weakens the completion standard. Retain the audit and inspect affected records manually before doing so.

|Change|Revert|Checks|
|---|---|---|
|Empty reuse, benchmark baseline and fixture inputs|feef77e947, 10d5f87710, 071016aaad|CurrentWorkerProof, Bench, StartCommit, test_evidence_quality|
|Strict pipeline and tree verification|1e26a3897c, 1147c4a1b5|CurrentWorkerProof, FinishReuse, DeliveryProof|
|Tool errors, synthetic trial and serial launch telemetry|5ce2312616, f5640277b2, d5c1e54080|test_sampo_flow, test_sampo_pipeline, Run, Parity|
|Receipt accounting|06c891d16e, 47247a3e6e|ChildUsage, Run, ReexecHandoff|
|Timeout reporting, plans and review attribution|41986a10a6, 4bb33c5536, 6beb809b0a, 264d251908|ChildUsageByTask, PlanWorkers, AuditRun|
|Pause detection and repair calibration|2c5201742b, db42356330|test_sampo_paused, test_sampo_quality|
|Worker target, findings and planning|da8ddce07b, 9053830e79, 409df8f033|PlanHeads, TaskShowInALane, DeadEndFindings, PlanScope|
|Usage and launch cohort reporting|45107f2fd8, 571090807b|test_sampo_flow|
|Review history, revert scan, return ancestry|74f079cd73, dfc11b3a6d, 9b94f533a8|RunRoute, test_pm_reopen, AncestorExitCodes|

The initial accounting change 9df2418afa broke the usage-limit wait path and was reverted in 9db852797b. That pair has no remaining effect. The corrected implementation uses a separate name for the module. Undo 06c891d16e before d5c1e54080 if reverting both.

The worker handoff selection passed 148 tests. The serial, routing and comparison selection passed 59, worker accounting and handoff passed 57, and the estimate selection passed 20. Five failures from an expanded evidence selection reproduced independently before the pipefail change. Four referenced absent test inputs. The fifth used the current checkout as its own benchmark baseline. With both issues fixed the expanded selection passed 143 tests. The follow-up empty-result selection passed 45. The reporting selection passed 24. Suites overlap. A shared-directory test that skipped in the private runtime passed separately. The test runner still emitted resource warnings.

After the final proof fix at feef77e947, the current implementation passed all eight paired historical cases and a fresh ten-task serial smoke run in 7.848 seconds. The 500-task result above uses the earlier recorded revision. Neither trial restarted the real runner.

## Verification measurements

See [the baseline](docs/BASELINE.md#inside-the-verification-queue) for the time window and retention limits. The unsuccessful launches accounted for 221,957.95 CPU seconds. There is no estimate of how much of that was avoidable. The 26 verify invocations included no successes. The 873 requeues remain distinct from this measure.

|Controlled change|Before|After|
|---|---:|---:|
|7 seconds of admission under a 20-second caller limit|27 s allowed|20 s allowed|
|Synthetic expired jobs requesting slots|16,024|0|
|Synthetic successful timing summary|6.53109 s|0.00131 s|
|Synthetic unstarted-job partition|0.83346 s|0.00020 s|
|Synthetic cleared-class lookup|0.11474 s|0.00205 s|
|State path inventory|910,360 KiB, 7.229 s|143,592 KiB, 4.430 s|
|Private terms scan|914,592 KiB, 7.521 s|147,268 KiB, 4.579 s|
|Test method and builder combinations across five families|127 runs|81 runs, same 81 unique cases|
|MASTER.md size|86,995 bytes|75,132 bytes|
|Archived ledger and brief reads for five label groups|5|1|

The summary microbenchmarks used 16,024 job tuples across 4,600 classes with 112 known failures. They time independent operations. The memory observations used fresh Linux Python 3.14.1 processes and peak resident memory. All 193 state entries produced the same digest before and after. The fixture exercises a known repair. Real model performance remains unmeasured.

Clean checkout comparisons used an empty home, private cache and runtime, offline dependencies and two low-priority workers. Six inherited cases in four classes failed out of 224 originally. At 7e2daa0db6 all 225 passed in 61.6 seconds. At 4c8114b04c all 226 passed in 60.8 seconds. In the expanded selection 15 cases across six classes failed out of 128. At 48b84cbbd0 all 132 passed in 72.6 seconds with zero failed and zero unstarted jobs. The original elapsed time was 68.6 seconds. This suite now performs additional checks, including real proof recording. It is not evidence of faster total test execution. The selections overlap and exclude much of the repository.

The maintenance snapshot includes the two Sampo display helpers. One used 3,839.5 CPU seconds over roughly 9,000 seconds of lifetime. The pause prevents further CPU use by those processes while preserving their RAM and open handles. No production tests were started, no live queue status was changed and no personal data or managed repository was altered by this follow-up.

### Verification rollback

For these changes revert on a new branch from top to bottom, left to right. Use git revert for the relevant commit and rerun the named checks before integration. Existing receipts and old log rows need no migration. Avoid reverting the recorder fix while running Smith.

|Change|Commits to revert|Checks|
|---|---|---|
|Smith replay|4c8114b04c|test_sampo_pipeline|
|Steward shared read and dispatch|48b84cbbd0, dd3b718c13|test_steward_labels, DeadFunctions|
|Smith receipt and recorder|18194dd145, 4dbfc7d47b|test_smith_budget, test_evidence_lane, test_evidence_env, test_code repair cases|
|Fixture exceptions and streaming inventories|d6faeb007d, 7e423b9b2d, df88cdc767|ConfigDir, test_private_terms, test_state_write_inventory|
|Fork helper and cost reporting|3a0938a64d, b8509dc915|test_cli_speed, test_sampo_flow|
|Job aggregation and import isolation|5b29cf4411, 99eb02060c|test_run, test_scheduler_flow|
|Expiry and admission priority|2e9083547c, 69a7641191|test_run_cache, deadline and admission tests in test_run|
|State paths, profiler and map|7e2daa0db6, 95dc9eea13, 3a68e10c17|test_state_write_inventory, test_prof, test_map_room, test_docs|
|Duplicate tests and runner fixture|0e6ee0928a, b67b936931|SuiteHygiene, test_lane_drive, test_lane_train, test_lanes, test_serve, test_steer_recur, test_task_verbs_in_lane|
|Deadline and observability|bb6e16e060|test_run_cache, test_run admission and result checks|

The combined check initially ran 468 tests and exposed one more fixture error. A long temporary path prevented the silent test server from binding its socket. All ten ForkServer checks then passed using the same deep path. Revert 090926d97c on the repair branch to undo the short socket directory and removal of its helper thread. The final production code also passed the intended regression and the adjacent check in all eight historical Sampo repair cases. No model was evaluated during that replay.

The combined 468-test rerun passed in 137.3 seconds at 679a93c026 using two workers. A separate selection then exposed a worker fixture race. The test of a subsequent run left a background warm-up writing into the next test's home. The ordered pair failed in all 12 trials, while the second test passed on its own. After waiting for readiness and closing inside the fixture, all 12 pairs and the mode-switch test passed. Revert c3a8660e06 to undo and rerun test_workers.WorkersFirst. This result concerns test isolation. It does not establish a production rate of worker misrouting.

The joint scheduler and worker selection passed 165 tests in 78.563 seconds. In a fresh checkout both new scheduler classes initially failed to import without the local Python search path. Loading the shared test harness fixed that. All 16 cases then passed through run.py with a clean environment. The nested runner timing reader produced seven unclosed-file warnings in the earlier selection. The focused warning check failed before the fix and passed afterward. Revert 1707cb1b9a for the file handling and 96ce461932 for the harness import. Verify with test_run.PerTestJobs and test_scheduler_flow using plugin/tests/run.py and no external PYTHONPATH.

## Delivery integrity validation and rollback

The 24-job comparison used local Git clones with independent HOME and cache, no local models or background work, two slots and the same class selection. The parent was 46ee6f0e64. The green rerun was 8657b5202d. The 107 verifier tests, 36 proof tests, 42 integration tests, 19 repeated-review and backoff tests, and the subsequent combined selection overlap. The combined selection at 76e503aa53 passed 414 tests across 47 jobs in 190.4 seconds with 360.6 CPU seconds. The 29 script tests and 12 historical pairs are separate. Run `python3 scripts/sampo_flow.py --steps --trees --tests` from Sampo for the read-only view.

For a rollback create a repair branch from foreman/build. First move the local run.integration-branch marker aside. Use `git revert COMMIT` on the relevant rows from top to bottom, retaining the original history. Check the listed tests in an isolated checkout, then fast-forward the build branch only if green. Leave all pending records and proofs intact.

|Commit|Change to undo|Checks|
|---|---|---|
|693407eb3c|Direct origin default ref read|Foresight, DoneUnlanded, LeftoverNoFactsIsKept, AuditPrepTrunkBase|
|7f810d6373|Synchronized evaluation prompts. Revert with 5d50fba110|PluginFiles, ContextTax|
|76e503aa53|Hold repeated reviews and expose them in status|RepeatedAuditRefusal, LeftoverBackoff, test_sampo_flow|
|6308bc4341|Four more historical cases|test_sampo_quality, scripts/sampo_quality.py|
|8657b5202d|Stranded close census and verifying events|test_sampo_flow|
|74c55923cc|Use complete failure summaries throughout the verifier|PmJudgeTimeout, PmIncomplete, PmShipCovers|
|a704caa696|Current regression proofs and strict validation|test_proof_red_on_unfixed|
|a9ea682bce|Opt-in verified integration branch|DoneUnlanded, LeftoverNoFactsIsKept, CloseLock|
|75778161e4|One index recheck during a concurrent changelog commit|CloseLock, RestartClose|
|de1a42a361|Separate verification, delivery and commit|DoneUnlanded, CloseFieldsTrailer, LaneFinishAllFiles|
|d141eac93e|Stacked and unmerged test setup|SelfCheck, CloseFieldsTrailer|
|c8abc4b7af|Declare test inputs for bookkeeping fixtures|FinishGaps|
|f4e1088b51|Load the command pattern only when needed|LazyPatterns|
|9fbbdcbb0c|Connect lead review dispatch|test_lane_drive, HelpRegistrations, EveryPathToTrunkIsReviewed|
|5d50fba110|Shorter operating rules, 6,433 to 6,359 characters|ContextTax, BoardVerbs|
|cfe881e224|Restore differential command in the map|CodeTreeDocs, MapRoom|
|72c56004ef|Shared tier names, four lost fixture classifications restored|Parity, ParityVerb, TiersUnchanged|
|e4c53d2dfa|Recognize worker exit in restart checks|test_proof_red_on_unfixed.Resume|
|1d630cd50c|Declare referenced proof outputs in Smith's change step|test_proof_red_on_unfixed.Unit and Run|
|4307096cf7|Exclude mixed and interrupted test results from positive verdicts|PmIncomplete, PmShapeFirst, PostMergeVerify|

The next three releases are a clean verification and reconciled backlog, a matched quality and price comparison, then a real 24-hour throughput trial. See [ROADMAP.md](docs/ROADMAP.md) and [GAPS.md](GAPS.md). The hold remains in place.

After the prompt synchronization and direct branch read, a fresh clone at 693407eb3c passed 206 documentation, release, context, audit, landing and branch checks in 53.1 seconds. These include the earlier failing evaluation consistency test. The full repository suite and live queue remain outstanding.

## Verification and rollback for the parallel delivery work

The reviewed releases passed the following overlapping selections. They must not be added as independent test counts.

* 349 repository and runner checks at a5c6a67d7f in 134.3 seconds.
* 327 verification, release, scheduling and worker cases at 96c649f175 in 177.8 seconds.
* 166 integration, re-exec, lane, close and worker cases at 9b43675e49 in 198.6 seconds. This includes the three-stage handoff and the failed-rebase regression.
* 30 reporting and recovery tests and 19 calibrated historical repair pairs. The paired tests require an assertion failure on the original defect, a green neighboring case and both green on the reviewed changes. An import error, skip or missing test fails calibration. The combined library at 9b43675e49 also passed both checks in all 19 pairs.

The [historical full run](docs/BASELINE.md#planning-evidence-and-test-reliability-on-december-15-utc) finished with exit 1 on 3b1155af41. It ran 30,758 tests in 9,604 seconds, with failures in 184 distinct classes. The 203 failed job identifiers include 20 methods from one browser class. Later focused checks cover individual repairs. Whole-suite acceptance on the current build remains open. The held production processes have not loaded this revision.

Use a clean repair branch off the local build and revert only the affected group, newest first. Rerun its tests and merge locally only after checks pass. No history rewrite or remote operation is needed. Reverting code leaves existing logs and evidence intact.

|Change|Revert order|Check again|
|---|---|---|
|Historical repair pairs|9b43675e49, a40e46f872|scripts/test_sampo_quality.py|
|Parallel workload and verified handoff|c6928d43c7, 9f5fc3714a|test_parallel, test_lanes.DoneUnlanded, test_lane_land.RestartClose|
|Worker setup failures and outdated simulated launchers|96c649f175, 8dc93286dc, 72fe1f1512|test_parallel.Parallel, test_serve.ParallelStart|
|Load limits and deadline estimate|a5c6a67d7f, 0e345cf265|test_pm_workload, test_check_progress.SizedDeadline, test_postmerge.PmKnownRedCap|
|Concurrent release waits on correct tree|345c7fce2e|test_full_pass_shared, test_release.ShipFromRecords|
|Retry status and strict batch scheduling|6c72ac1aba, 5fd83235e2|scripts/test_sampo_flow.py, test_pm_strict_batch|
|First failure feedback and test inventory|cae9ea7d40, a3dc365b88|test_pm_first_failure, test_run.ClosureReuse. Preserve the independent retired foresight entry removal|
|Strict receipt validation, sharing, release provenance|56e1db6596, 1b6d6d006c, 8781bbb657|test_postmerge, test_release.ShipResume, test_release.ShipFromRecords|

To roll back the entire series, work backward through the actual Git log to 3b1155af41, as some groups touch the same functions. Keep the test fixtures on a separate branch if reverting the implementation. The next releases remain whole-proof backlog settlement, matched model quality and cost, and an unattended measured day. Details and the hold conditions are in [ROADMAP.md](docs/ROADMAP.md) and [GAPS.md](GAPS.md).

## Brief timing and accounting follow-up · December 15 UTC

With 653 extra worktree registrations, skipping expired checkouts reduced median M-tier briefing from 684 ms to 187 ms over five samples each. No criterion was run. The old version reported ten failures, the new version marked all ten as unrun. [BASELINE.md](docs/BASELINE.md) gives the fixture and each timing. This leaves the original loaded 444-second incident open.

The weekly context report counted 20,511 characters of hook records for five visible characters in the regression case. It now uses the same visible fields as the detailed context breakdown. Workset input usage had lost 31 of 100 input tokens in another fixture because a provider used cache_write. It now counts those tokens exactly once even if both spellings occur. These are corrections to measurement, with no demonstrated reduction in provider bills. All 56 selected cost, workset and call-card checks passed in 13.2 seconds. To undo on a branch, revert 51f57799ca for the workset count or dbc48b432a for weekly context. The earlier brief timing change is a88068abb4.
