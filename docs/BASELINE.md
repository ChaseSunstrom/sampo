# Sampo baseline

## December 22 at 11:24 UTC · Latest live windows before release

| Live measure in the preceding 24 hours | Dec 21 | Dec 22 |
|---|---:|---:|
| Verified deliveries / unique closes | 28 / 29 | 10 / 24 |
| Timed tool steps p50 / p95 in ms | 22 / 8,289 | 332 / 2,933 |
| Failed timed steps | 23 / 2,921 (0.79%) | 1,325 / 167,560 (0.79%) |
| Worker retries / launches | 0 / 0 (undefined) | 0 / 11 (0%) |
| Recorded stalls / observed timeouts | 0 / 0 | 0 / 6 |
| Tokens per verified delivery | Unknown | Unknown |

Run `python3 -BI scripts/sampo_flow.py --steps --inbox` with
`--start 2026-12-21T11:24:00Z --end 2026-12-22T11:24:00Z`.
Move both dates back a day for the first column. Read `all_tools`
for timed tool events, including failed calls. The session-linked
subset had 166,319 timed events in the later window. Reported
usage totaled 93,101,885 tokens including 76,913,530 cache reads.
One row lacks token counts and seven lack prices. No verified close
has matching task-level usage. Keep cost per delivery unknown.

For the interval starting at 09:25 UTC add
`--trees --contracts --batches`. The inventory is current at the
time of the read and may change after the window boundary. Of 1,829 open
briefs, 1,038 were blocked, 457 captured, 275 planned, 30 active,
13 verifying and 16 deferred. The 1,599 work units include 132
batches. The 308 visible inbox entries overlap the briefs.
The local branch census at 11:25 UTC counted 765 names outside
live, representing 748 tips. Of 174 branches named `foreman/T-*`,
94 were outside the open index, 33 lacked returns, 27 had changes
requested, nine were unbound, six had stale returns and five had
current returns. None had a current acceptance marker. The 472
branches outside staging included 172 such names. These counts
overlap and cannot establish the number of merge-ready tasks.

Local evidence is under `coord/offline-128/metrics-1422-results`.
For repeated remote failures see `routing-1423/leads.tsv` and
`summary.json` under the same private root. Compare the job name,
worker and printed reason digest in each run, then require a
separate successful local rerun event for each job and worker.

## December 22 at 11:07 UTC · Diagnostic coverage and machine load

| Diagnostic ending UTC | 08:49:11 | 10:26:37 |
|---|---:|---:|
| Tests run | 32,173 | 42,926 |
| Classes failing / scheduled | 555 / 6,643 | 291 / 6,648 |
| Failed jobs | 963 | 363 |
| Unrun jobs | 2,936 | 0 |
| Partial jobs | 143 | 176 |
| Wall seconds | 5,403.9 | 5,148.9 |
| CPU seconds | 11,272.43 | 12,416.09 |

Source files are `night/fleet/record-second.json` and
`record-third.json` under the local Claude operations cache. Compare
`classes_failed` with `classes`, and `n_failed` with job counts.
Both report `partial=true` and `ok=false`. Workloads and coverage
changed. The 255-second wall reduction came with 1,143.66 more CPU
seconds. These figures cannot establish an autonomous speedup.

The third run on `b48a79d6f3` started at `9abed63c840d06e7` and
ended at `f6e263bd23e352c5`. Using the file list from
`plugin/tests/run.py` in `tree_id`, the only extra input needed
to reproduce the second value was `plugin/tests/risk.json` (182
bytes). Isolated replay of the push-held fixture on `a237ccec89`
observed one write attempt in the suite before the fixture change
and zero after. Both test bodies passed. See
`coord/offline-128/profile-1397-results/{base,candidate}1410/log`.

From 10:44:14 to 10:44:28 UTC, deltas from `/proc/stat` and cgroup
`cpu.stat` showed 15.98 of 16 logical CPUs busy. The session scope
containing Claude used 12.05 cores, the two isolated replay scopes
used 0.55 and Sampo user services used 0.11. Other processes share
the session scope. At 10:44:36 it held 13.02 GiB anonymous memory,
20.90 GiB file memory including 8.72 GiB shared memory, and 5.34 GiB
kernel memory including 4.86 GiB reclaimable. Its recorded OOM kill
count was zero. This short sample cannot explain a prior reboot.

## December 22 at 10:15 UTC · Fixed four-lane workload

The [report](../REPORT.md) compares direct Git processes on the same
synthetic four-lane project. Each run selected the next task, previewed
finish with no audit and accepted a lane with two audits. The command
exit codes stayed 0, 1 and 0. The fixture checked for the missing audit
and intercepted the request to launch the check. It excluded setup
and grandchildren. Host contention and CPU quotas varied.

| Input | Repetitions | Git starts in each run |
|---|---:|---:|
| `2d469f7dd5` | 2 | 214 |
| `184f5ba0ad` | 2 | 83 |
| Same input plus the review change now at `58cc93e427` and test fixture repair | 1 | 79 |

Local evidence under `~/.cache/claude-ops/coord/offline-128/`
includes `profile-1328-results/{sample1332,sample1334}/log` and
`git-1361-results/{new4,new4b,after4}/log`. In each file, sum
`audit.git` across the three command records. The final record checks
the lane count and number of launch requests. No timed step, task,
model or token count below includes these synthetic runs.

## December 22 at 09:25 UTC · Live delivery before release

| Live measure, 24 hours ending at 09:25 UTC | Dec 21 | Dec 22 |
|---|---:|---:|
| Verified deliveries / closes | 29 / 31 | 12 / 26 |
| Tool step p50 / p95 in ms | 28 / 10,736 | 350 / 2,644 |
| Failed steps / all timed steps | 30 / 2,896 (1.04%) | 1,204 / 155,043 (0.78%) |
| Worker retries / launches | 0 / 0 (undefined) | 0 / 11 (0%) |
| Recorded stalls / worker timeouts | 0 / 0 | 0 / 6 |
| Tokens per verified delivery | Unknown | Unknown |

Use `scripts/sampo_flow.py` from `c25bf86332` with
`--steps --inbox`. For the later window the arguments are
`--start 2026-12-21T09:25:00Z --end 2026-12-22T09:25:00Z`.
Move both dates back one day for the earlier comparison.
Use `all_tools` to include timed tool failures. These are tool
observations across sessions, including supervised work. They do
not measure model latency. Compare the launch cohort separately.
Of nine observed worker runtimes in the later day, six timed out
and three exited. No worker launched in that day had verified work
by the cutoff. Retries count worker relaunches only.

Of the 26 closes, six were weak, seven awaited linked checks and one
had a later gate refusal. The 12 remaining verifications had no
matching task-level usage rows. The later project total was 93,087,604
tokens including 76,910,835 cache reads. One record lacks tokens
and seven lack a price. Reported spend of USD 13.76 is partial.

With `--trees --contracts --batches` the live snapshot taken just
after the cutoff showed 1,826 open briefs in 1,596 work units.
The 1,033 blocked, 454 captured, 275 planned, 35 active, 13 verifying
and 16 deferred briefs include the 305 visible inbox entries.
Across the final 50 minutes there were 5,804 timed steps, 45
failures, zero worker launches, zero closes and zero verifications.

Two matching Git reads at 09:26 UTC counted 758 local branches
outside live (741 distinct tips, 174 task branches) and 476 outside
staging `c25bf86332` (468 distinct tips, 172 task branches).
Use `git for-each-ref --no-merged=REV --format='%(refname:strip=2) %(objectname)' refs/heads`.
These populations overlap. Reachability alone cannot distinguish
new work from a change already ported under a different commit.

## December 22 at 04:30 UTC · Adjacent 24-hour windows

Both windows precede the nine changes tested on staging revision
`76541fd93c`. They describe delivery on the running system. They
overlap earlier windows in this file.

| Measure | Ending Dec 21 | Ending Dec 22 |
|---|---:|---:|
| Verified deliveries / closes | 30 / 33 | 15 / 29 |
| Steps including recorded failures | 2,240 | 122,142 |
| Step p50 / p95 in ms | 42 / 24,922 | 411 / 2,359 |
| Failed steps | 20 (0.89%) | 958 (0.78%) |
| Retries / launches | 0 / 0 (undefined) | 0 / 11 (0%) |
| Recorded stalls / worker timeouts | 0 / 0 | 0 / 6 |
| Tokens per verified delivery | Unknown | Unknown |

Of the 29 closes, six lacked strong evidence, seven still needed
linked checks and one was refused later. No launch in this window
yielded a verified delivery by the cutoff. Nine workers reported
an exit. Three were blocked and six timed out after about an hour.
The 958 failures accumulated 9,676 seconds across concurrent
operations. Exit 143 accounted for 4,755 seconds across 14 events.
An exit code alone cannot identify who stopped a process.

The later window includes 90,417,261 project tokens, one incomplete
token record and seven missing prices. Neither day had metered
usage matched to verified IDs. Assigning the project total to those
IDs would include the cost of unrelated and unfinished sessions.

At collection there were 986 blocked, 881 captured, 551 planned,
138 active, 53 verifying and 18 deferred items. These sum to 2,627.
The 377 visible inbox entries were already captured. Only five
listed criteria and seven described steps. A task matching a
commit still needs its own delivery evidence.

Reproduce using `scripts/sampo_flow.py --steps --inbox` with Python
in isolated mode and UTC `--start` and `--end` at 04:30 on adjacent
dates from December 20 to 22. Read `all_tools`, `worker_runtime`,
`launch_cohort` and `spend.linked_tokens_per_verified`. The queue
is current at collection time. The private audit in
`offline-128/metrics-1042` pins the reader, windows and result
checksums. As before, the process namespace cannot establish
whether a live runner is present.

## December 22 at 03:18 UTC · Adjacent 24-hour windows

| Sampo measurement | Dec 21 | Dec 22 |
|---|---:|---:|
| Verified tasks / all closes | 28 / 31 | 17 / 31 |
| Timed steps including tool failures | 2,206 | 104,468 |
| Step p50 / p95 in milliseconds | 42 / 25,147 | 409 / 2,314 |
| Failed steps | 19 (0.86%) | 862 (0.83%) |
| Worker retries / launches | 0 / 0 (undefined) | 0 / 11 (0%) |
| Recorded stalled tasks / worker timeouts | 0 / 0 | 0 / 6 |
| Token use per verified task | unknown | unknown |

Zero of 28 and zero of 17 verified IDs had linked metering. The
second window records 89,836,722 tokens across the project with
one incomplete entry and seven missing prices. There is no basis
for a verified-task cost comparison. Six weak closes, seven
without linked checks and one later refusal explain the 14
excluded IDs. None of the 11 launches yielded a verified result
by cutoff. Of nine observed exits, three were blocked and six
timed out. The isolated reader saw a stale runner record. It
cannot inspect live workers outside its process namespace.

Use `python3 -BI scripts/sampo_flow.py --steps --inbox` with
`--start` and `--end` at 03:18:00Z on successive dates from
December 20 through 22 inclusive. Use `all_tools`, `worker_runtime`,
`launch_cohort` and `spend.linked_tokens_per_verified`. Private
receipts are in `offline-128/metrics-1015`. The queue in both
outputs reflects collection time. It cannot reconstruct a past
queue. The intervals overlap earlier readings in this document.

### Staging test discovery on identical inputs

Before and after `b44e6018d3`, compare discovery on the same
702 commits for 644 staging holds from `1a47f8f7a7..83c6c1c1f0`.
This exercises the selector scanner before task attribution.
The input comprises 349,846,795 bytes in 1,394 Git objects.

| Static scan | Earlier | Batched |
|---|---:|---:|
| Objects skipped by the aggregate byte limit | 1,334 | 0 |
| Objects parsed successfully | 60 | 1,392 |
| Tasks with test leads | 20 | 501 |
| Named methods | 36 | 1,078 |

Two versions could not be parsed. Their modules were excluded.
One earlier lead dropped out and 482 new ones appeared. Among
451 briefs without criteria, 354 have at least one test lead.
The replay resumed from immutable object IDs after interruptions.
It compares coverage only. A cold scan takes more CPU than one
that truncates the input. See `offline-128/inventory-1009-results`
and the separate staging report for the ownership restrictions.

## December 22 · Planning and train measurements

| Controlled workload | Before | After |
|---|---:|---:|
| Budget reads, estimates and notices, each, for 980 denials | 980 | 39 |
| Model submissions in that replay | 0 | 0 |
| Runner launches for 16 overlapping class sets | 16 | 1 |
| Direct Git subprocesses in the same case | 17 | 0 |
| Elapsed seconds for that case | 9.892 | 1.027 |
| Ledger waits requested for one busy quarantine | 120 s twice | 1 s once |

The Sampo runner log, lines 43699 through 45431, contained 980
planning refusals from 23:58:24 UTC on December 11 to 04:42:18 on
December 12. All had already spent the day limit. T-11518 had 875,
T-12185 had 90 and T-12480 had 15. The median interval was six
seconds. The same task followed itself 798 times.

The private replay used the recorded timestamps, prices and task
IDs with the two planner versions on `a2d2fada0d`, a fixed local
day, one process and simulated accounting and submission. Ledger
reads fell by 96.0%. The 16-park comparison on `60d91b7295`
used real Git and test runners with simulated brief storage. It
took 89.6% less time in one pair of runs. The ledger test on
`222420f8cf` recorded requested lock timeouts under simulated
contention. It did not sleep for four minutes.

The first two changes reached staging in `222420f8cf`. These
isolated comparisons measure scheduling work. A verified daily
rate and model cost after release still require an observed run.

Evidence under `offline-128` includes
`joint-946-results/plan992/count.json`, `joint-946-results/replay-plan-992/log`,
`parks-990-results/profile-{red,green}/log` and
`joint-946-results/ledger-{red,green}1000/log`.

## December 22 at 00:22 UTC · Activity increased while verified output fell

| 24 hours ending at 00:22 UTC | Dec 21 | Dec 22 |
|---|---:|---:|
| Verified unique tasks / closed | 30 / 33 | 18 / 32 |
| All timed tool steps, including failures | 1,953 | 46,574 |
| Step p50 / p95 in ms | 38 / 28,976 | 257 / 1,372 |
| Failed steps | 19 (0.97%) | 470 (1.01%) |
| Worker retries / launches | 0 / 0 (undefined) | 0 / 11 (0%) |
| Recorded stalled tasks / worker timeouts | 0 / 0 | 0 / 6 |
| Tokens per verified task | unknown | unknown |

These are adjacent observations. No release comparison or controlled
restart has run. The second window has 14 excluded closes. Six are weak,
seven await linked checks and one has a later refusal. All 18 verified
deliveries originated outside the 11 launches. Nine exits matched, six
timed out and three returned zero with a block. Two have no matched exit.
The stale runner view showed no workers. Worker retries count readmission,
not calls inside a review. The review log lists 33 read retries in 62 calls.

Use `scripts/sampo_flow.py --steps --inbox` with UTC `--start` and
`--end` at 00:22 on consecutive dates from December 20 to 22.
The local evidence in `~/.cache/claude-ops/coord/offline-128` includes
`metrics-907/{windows.sh,flow-21.json,flow-22.json,timing.log}` and
`metrics-909/mix.json`. Use `all_tools`. Excluding failure events drops
382 newer steps. All included calls had timings. No verified ID in either
window matched usage. The newer project total of 87,316,921 recorded tokens
contains unrelated work and one row lacks token counts. Seven rows lacked
pricing. Model latency, queue wait and cost per verified task remain unknown.

| Newer failure signature | Calls | Total seconds |
|---|---:|---:|
| Exit 143 | 10 | 4,478.6 |
| Finish refused | 30 | 987.9 |
| Expected answer | 10 | 946.6 |
| Timeout | 22 | 527.2 |
| Command refused | 58 | 510.5 |
| Exit 1 | 33 | 319.6 |
| Exit 124 | 2 | 134.8 |
| Unknown | 98 | 40.8 |
| Missing | 166 | 28.2 |
| Exit 2 | 23 | 17.2 |
| Exit 128 | 2 | 2.4 |
| Invalid | 14 | 0.6 |
| Exits 3 and 129 | 1 each | <0.1 each |

These labels cover all 470 errors and 7,994.547 summed seconds.
Signals and return codes alone cannot identify who stopped a process.
Parallel durations overlap. The mixed workload matters. Read, Grep and
Glob grew from 678 calls (34.7%) to 39,858 (85.6%). Excluding them, p95
fell from 59,717 to 22,699 ms. The 230 commands classified as verification
by their target labels took 14,733.9 summed seconds. Of these, 24 failed.
Check actual inputs before suppressing a repeated command.

### Paired local checks

On December 22 each check ran seven alternating warm pairs inside
a private, network-isolated fixture with a 43% single-CPU quota.
CPU and elapsed medians measure one operation in milliseconds.
Elapsed time depends on quota scheduling and competing builds.

* **Builder lessons.** A synthetic index of 4,096 tasks contained three
  matching lessons. The reference scanned the full warm brief corpus with
  non-brief sources empty. The candidate reused the loaded index and
  shortlisted up to 32 bodies. All pairs selected the same three IDs.
  Median CPU fell from 86.33 to 15.69 ms and elapsed time from 199.86 to
  15.82 ms. This measures one controlled query. Archive-only and body-only
  matches can be missed. Explicit full recall retains the original search.
  See `series-955/measure.py` and `series-955/synthetic.log`.
* **Worker identity.** The input contained 4,433 tracked plugin files,
  75,957,115 bytes. All pairs produced the same tree ID. The cache held
  4,412 entries. Median CPU fell from 107.22 to 33.99 ms and elapsed time
  from 274.16 to 90.36 ms. In the first uncached pair CPU rose from 109.50
  to 140.43 ms and elapsed time from 225.39 to 312.43 ms. The warm path
  assumes a local filesystem with reliable change timestamps. Remote
  checksum verification remains enabled. See `series-959/measure.py` and
  `series-959/speed.log`.

Both comparisons exclude test execution, model work and merge queues.
They provide no estimate of sustained deliveries or model quality.

## December 21 at 23:50 UTC · T-10339 repeated counter benchmark

| Median across 33 hot samples per version | 45293eda | 79f024b7 | Reduction |
|---|---:|---:|---:|
| Wall time | 107.3 ms | 78.9 ms | 26.47% |
| Python process CPU | 42.43 ms | 26.27 ms | 38.09% |

Three interleaved trials per version used 11,229 metadata records and
1,690 local heads from a315b0e11a. Both versions received the same
preloaded backoff state. Each trial made 16 calls and dropped the first
five for timing. Each call found 27 unknown and zero confirmed unlanded.
No additional branch comparisons ran on the hot path. CPU excludes Git
children. This measures only the counter in isolation. Worker throughput,
the full command and cold comparisons require separate measurements.
Run `python3 -BI compare.py` in the private metric-886-results directory
to recompute the medians from the six logs after checking SHA256SUMS.

## December 21 at 23:32 UTC · Include timed failures in the latency sample

| Two 24-hour windows ending at 23:32 UTC | December 20 | December 21 |
|---|---:|---:|
| Verified tasks / distinct closes | 28 / 31 | 19 / 34 |
| Automatic launches / verified among launches | 0 / 0 | 11 / 0 |
| All timed tool calls, p50 / p95 in ms | 43 / 33,756 | 88 / 4,698 |
| Failed or refused timed calls / total | 18 / 1,781 (1.01%) | 206 / 10,567 (1.95%) |
| Scheduler readmissions / launches | 0 / 0, undefined | 0 / 11 (0%) |
| Recorded stalls / worker timeouts | 0 / 0 | 0 / 6 |
| Linked tokens per verified task | Unknown | Unknown |

These observations use adjacent UTC windows on a315b0e11a. Both include
all timed tool and tool_fail events for Sampo. No event in either sample
lacked a duration. The earlier tool-only comparison would give 43 /
33,226 ms then 86 / 4,181 ms and 11 / 1,774 then 73 / 10,434 refusals.
Keep the two definitions separate. A tool step excludes inference,
scheduling and time spent between tools. The later 206 include 10
expected negative responses. See the groups in the diagnosis.
Usage coverage was zero of 28 and zero of 19 verified tasks.
Readmissions exclude the 11 existing lanes taken back by this runner.

Run `python3 -BI scripts/sampo_flow.py --start 2026-12-20T23:32:00Z --end 2026-12-21T23:32:00Z --steps --inbox`
and shift both endpoints back one day for the earlier comparison.
Use `all_tools`, `launch_cohort`, `worker_runtime` and
`spend.linked_tokens_per_verified`. Private receipts under
`offline-128/metrics-878` pin f03ec128 and the shared build, the exact
commands in windows.sh, both snapshots and the session join in timing.py.
The backlog and runner fields are current at collection. Replaying a time
range later cannot reconstruct their historical state.

### Nine returned workers since 20:52 UTC

The three zero exits remain blocked. Six other sessions ended in timeouts.
Two were live at 23:32. All nine exits matched a builder usage record.
The six timeout rows below account for 21,676.338 worker seconds. Worker
times overlap. No completed task can be attributed to these six rows.

| Task | Seconds | Unweighted tokens | Weighted equivalents |
|---|---:|---:|---:|
| T-10325 | 3,600.506 | 3,701,779 | 637,423 |
| T-10328 | 3,600.455 | 5,363,185 | 867,218 |
| T-10331 | 3,673.218 | 4,131,046 | 682,965 |
| T-10333 | 3,600.598 | 2,581,513 | 436,165 |
| T-10339 | 3,600.433 | 11,612,314 | 1,718,432 |
| T-10341 | 3,601.128 | 4,575,051 | 829,516 |

The raw total of 31,964,888 comprises 596 fresh input, 217,765 output,
30,957,269 cache reads and 789,258 cache writes. The ledger separately
reports 5,171,719 weighted input equivalents. No confirmed dollar price
was available for the timeouts. Nine exits averaged 2,502.617 seconds.
At that service time, three continuously busy workers with perfect
first-pass yield and no integration delay could produce about 104 results
per day. At three workers the 500 target requires 518.4 seconds per
verified task including failed attempts. The observed cohort yielded
zero verified results. Measure the next cohort before increasing workers.

## December 21 at 23:00 UTC · Nine resumes, six exits and no verified delivery from them

| Two 24-hour windows ending at 23:00 UTC | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified deliveries / distinct closes | 29 / 33 | 20 / 35 |
| Automatic launches / verified from those launches | 0 / 0 | 9 / 0 |
| Tool step p50 / p95 in milliseconds | 44 / 30,991 | 36 / 11,361 |
| Timed tool errors / steps | 11 / 1,810 (0.61%) | 74 / 5,774 (1.28%) |
| Readmissions per launch | 0 / 0, undefined | 0 / 9 (0%) |
| Recorded stalls / worker timeouts | 0 / 0 | 0 / 3 |
| Tokens per verified task | Unknown | Unknown |

These are live observations. The denominator for timing is a measured tool
step. It excludes time spent thinking, waiting for a reviewer or in the
scheduler. The retry counter is a scheduler readmission. It excludes tool
and review repetitions. A timeout is an observed stop even when no
separate stall event was emitted. Of the later 35 closes, six had weak
evidence, one lacked its gate, seven had pending linked checks and one
had a subsequent refusal. None of the 20 verified IDs matched task
usage in this interval. The earlier coverage was also zero of 29.

### Where the builder budget went

Six session hashes matched six builder usage rows. The first three workers
exited zero and remained blocked. The next three timed out. At 23:00:02
the host confirmed the runner and T-10333, T-10339 and T-10341 by PID
and process start ticks. There were three existing workers, two configured
slots at that instant and zero free slots. This does not establish how
many workers the machine can sustain.

| Task | Occupied seconds | Raw tokens including cache | Weighted input equivalents | Result |
|---|---:|---:|---:|---|
| T-10163 | 131.944 | 460,424 | 129,042 | Blocked |
| T-10276 | 188.737 | 825,220 | 204,041 | Blocked |
| T-10324 | 526.533 | 583,197 | 145,977 | Blocked |
| T-10325 | 3,600.506 | 3,701,779 | 637,423 | Timeout |
| T-10328 | 3,600.455 | 5,363,185 | 867,218 | Timeout |
| T-10331 | 3,673.218 | 4,131,046 | 682,965 | Timeout |

The three timeouts consumed 10,874.179 worker seconds, about 3.02
worker-hours. The workers overlapped. Their 13,196,010 transcript tokens
include 12,743,049 cache reads, 360,098 cache writes, 284 fresh input and
92,579 output tokens. No price was reported for these sessions.
The ledger's 2,187,606 equivalent tokens use `cost.weighted` in
`serve._record_session`. Do not add those units to the raw total.

All 140 Sampo spend rows together recorded 48,368,314 tokens and
$7.3645 in known charges. Four lacked a price and one lacked usage.
There were 25 repeated read attempts out of 48 review calls. Of those
25, 24 had at least partial token counts totaling 7,449,573. None
had complete per-call pricing. Reviews and sessions overlap the total.

### Tool failures and scope traffic

The wider event stream records 18 failures and 820.260 cumulative
seconds on December 20, then 169 and 5,523.590 on December 21.
The groups below describe the first recorded signal. A signal alone
cannot identify who stopped a process. Events can overlap in time.

| December 21 group | Events | Cumulative seconds |
|---|---:|---:|
| Exit 143 | 6 | 2,820.455 |
| Finish refused | 31 | 989.523 |
| Expected answer | 10 | 946.614 |
| Command refused | 43 | 373.959 |
| Exit 1 | 28 | 253.000 |
| Exit 124 | 1 | 104.083 |
| Timeout | 1 | 20.144 |
| Exit 2 | 19 | 14.444 |
| Unknown | 4 | 0.678 |
| Invalid | 7 | 0.542 |
| Missing | 17 | 0.093 |
| Exit 3 | 1 | 0.029 |
| Exit 129 | 1 | 0.026 |

For the six lane syncs, compare paths in each scope note with the
first-parent delta. Remove every path changed by the lane before
the merge or differing from trunk afterward. This leaves 11,461
of 11,462 notices. All six second parents were a315b0e11a. These
are candidate imports. Git history cannot prove the working tree
at hook time or recover the time saved. A mixed linked-worktree
fixture excluded 32 imports and retained all five builder changes.

### Reproduction

Run the same read-only collection as at 22:00 with both cutoffs
advanced one hour. The script SHA256 starts 3ab9f8b97215. The shared
tree was at a315b0e11a. The private script at 8f174cd5 matched the
earlier collector byte for byte.

```sh
for day in 20 21
do
    python3 -BI scripts/sampo_flow.py --steps --inbox \
        --start "2026-12-$((day - 1))T23:00:00Z" --end "2026-12-${day}T23:00:00Z"
done
```

The aggregate receipts under `offline-128/metrics-862` include
`flow-20.json` (5efa159871c2), `flow-21.json` (254edf0c15af),
`scope.log`, `usage862.log` and the separate host check in `host.log`.
The collector has its own PID namespace. Only the host check establishes
worker liveness. At collection the queue had 3,657 open records, including
1,608 captured, 1,480 planned, 220 active, 67 verifying, 251 blocked
and 31 deferred. The 872 visible inbox items overlap that total.

## December 21 · Release and recovery checks after the 22:00 UTC cutoff

These comparisons use a separate 22:00 cutoff. Extra tests, simulated matches
and branch ports add zero to their verified delivery totals.

### T-10163 first-review comparison

In the 14 days ending 2026-12-21 22:00 UTC, there were 452 tasks
with a first observed pilot review. Exclude 31 missing or ambiguous intent
verdicts and 27 unknown verdicts. Of the other 394, 289 required changes
on intent and 105 had an affirmative intent verdict. Only 12 of the 105
also had all recorded reviewers clean and an explicit reviewed event on
the same tip. The other 93 provide no clean control. Exclude cached or
partial intent judgments, prior reviews and different-tip verdicts.

The Sampo project ledger and the local integration branch reflog provided
the review times and the contemporaneous branch positions. Resolve each
first tip uniquely, reject equal-second ref changes, check commit dates and
available tree stamps, then diff from the merge base. Use the retained
brief and apply the train's commit trailer and eligible subject rules.
All 301 tips resolved. Only 12 carried an independent tree field. All 301
briefs changed since review. The reflog may differ from the integration
tree a reviewer used. Exact historical coverage is therefore unknown.

| Retrospective variant | Intent changes flagged / 289 | Clean flagged / 12 |
|---|---:|---:|
| Brief or changed changelog only | 108 | 1 |
| Also count explicit commit trailers | 97 | 1 |
| Also count eligible task subjects | 69 | 0 |

The final estimate flagged 3 empty diffs, 22 scope misses, 20 missing
changelog lines, 14 missing measurements and 17 missing batch references.
These overlap. Some would already be stopped by earlier checks. A match
does not establish the reviewer's reason or the cost of a prevented round.
The same sample informed the correction and cannot serve as a holdout.
Keep the default advisory and collect new first-review outcomes.

Private aggregate receipts under `offline-128/replay-842` include
`pinned.log`, `est.log`, `trailer.log` and `subject.log`. The original
historical control is insufficient for enabling automated returns.

### Four card comparisons in one pass

Use the same 14-day interval, exact Sampo checkout or Sampo lane working
directory, corresponding task records and top-level session files only.
The network-isolated scan read 6,856,384,013 bytes across 1,888 files
in 272.4 seconds. It retained counts only. There were 20,552 distinct
Bash IDs from the shared checkout and 57,587 from task lanes. The scan
skipped 1,034 long or incomplete records and three malformed candidates.
The live file set can change. Results use the first 2,000 command
characters and the four unchanged hand pattern lists in the combined
checkout. The receipt is `offline-128/history-853/scoped.log`.

| Task and card | Shared | Lanes | Total | Only this card | Threshold |
|---|---:|---:|---:|---:|---:|
| T-10324 md-section | 206 | 359 | 565 | 3 | 300 |
| T-10325 jsonl-tally | 87 | 183 | 270 | 230 | 800 |
| T-10328 file-outline | 1,580 | 3,154 | 4,734 | 2,970 | 1,500 |
| T-10331 code-slice | 4,315 | 14,248 | 18,563 | 16,411 | 5,000 |

Of 78,139 calls, 21,812 matched at least one pattern and 2,198 matched
several. These are opportunities for comparison. The narrower scan is
different from the profile-wide backtest. It establishes neither that
the card was suitable for every match nor that any tokens were saved.
No broader session corpus was supplied to a task branch.

### Card replay memory

With 256 synthetic Bash calls returning 32 KiB each, the old backtest
peaked at 8,691,582 bytes of traced Python allocations. The new version
peaked at 306,369, 304,913 and 307,353 bytes across three runs with the
same 8,388,608 result bytes counted. The worst of those peaks is 96.46%
lower. This measures Python allocations in a fixture. It does not
measure total process memory or GPU use. Retained memory still scales
with the number of distinct tool IDs and the largest single record.
One repeated ID previously produced two hits and six bytes. It now
produces one hit and three UTF-8 bytes from the latest result.
See `backtest-854-results/{sizeRed854,size854,meter854}`.

## December 21 at 22:00 UTC · Six automatic resumes

| Non-overlapping 24 hours ending at 22:00 UTC | Dec 20 | Dec 21 |
|---|---:|---:|
| Distinct verified tasks / closed | 29 / 37 | 25 / 39 |
| Distinct automatic starts / verified from these starts | 0 / 0 | 6 / 0 |
| Run resumes / sessions ended | 0 / 0 | 6 / 3 |
| Recorded readmissions / stalls | 0 / 0 | 0 / 0 |
| Readmissions per launch | Undefined | 0 / 6 |
| Timed tool step p50 / p95 in ms | 44 / 30,345 | 34 / 9,060 |
| Timed errors / steps | 13 / 1,889 | 74 / 5,436 |
| All tool failure events / attributed seconds | 21 / 1,152 | 160 / 3,796 |
| Verified tasks with linked usage | 0 / 29 | 0 / 25 |
| Tokens per verified delivery | Unknown | Unknown |

The timed error rate rose from 0.69% to 1.36%. The failure-event
series includes additional events. Four exit-143 events account for
1,920 of the 3,796 failure seconds. A signal alone does not identify
who stopped the work. Finish refusals account for another 990 seconds
over 31 events. Times can overlap. They are not a wall-clock estimate.

On December 21, seven closes lacked completed linked checks, six were
weak and one had a subsequent refusal. No verified delivery belonged to
the six automatic starts. A recorded readmission is a scheduler event.
It does not count repeated tool calls or review attempts. The three
completed sessions all exited zero with blocked briefs. The other
three workers were still running at the cutoff. Zero stall events
therefore cannot establish unattended health.

The later window includes 101 usage rows with 26,042,485 observed
tokens including cache and $5.1379 reported spend. One row lacks a
price and one lacks usage. Twenty-five of 48 review attempts were
read retries. Twenty-four of those report at least 7,449,573 tokens
including cache. All 25 lack complete itemization and prices. These
measurements overlap. Neither a per-delivery saving nor a comparable
model quality change can be inferred.

### Reproduction and observation limits

Private metrics-834 uses `scripts/sampo_flow.py` at f4b02b3970e9 with
the shared repository at a315b0e11a. Run the following with the Sampo
state mounted read-only. Only the return ownership check differs from
the previous measurement script.

```sh
for day in 20 21
do
    python3 -BI scripts/sampo_flow.py --steps --inbox \
        --start "2026-12-$((day - 1))T22:00:00Z" --end "2026-12-${day}T22:00:00Z"
done
```

Output hashes begin b2251cf59aea and 6aed99895f99. Queue fields are
current at collection around 22:03, with 3,655 open records including
1,638 captured, 1,451 planned, 217 active, 67 verifying, 251 blocked
and 31 deferred. The 902 visible inbox entries overlap this set.
The measurement process had a separate PID namespace. Ignore its
`runner_status` and `workers_now` fields. The independent host check
at 22:09:56 compared PID and start ticks for the runner and three
workers, as recorded in metrics-834/host.log. It found all four live.

## December 21 at 21:15 UTC · Interrupted reviews and returns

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

The two non-overlapping days reflect supervised operations on Sampo.
Zero automatic starts leave the retry denominator empty. Timed tool calls
exclude model latency. The broader failure view includes separate failure
events. Six weak closes, six pending linked checks, one missing gate and one
subsequent refusal explain the 14 excluded closes on December 21. The shift
from 33 verified at 20:42 to 31 at 21:15 reflects the rolling window.

The 72 cost records contain 15,073,960 observed tokens, including 12,521,947
cache reads, 2,042,652 cache writes, 808 fresh input and 508,553 output.
Reported spend was $2.2472. One price and one usage record are missing.
Do not divide this spend by closes. No verified task matched a complete meter.

Within those records, 20 reviews reported 13,699,936 tokens including
11,402,603 cache reads. Of 43 recorded attempts, 23 were read retries.
Twenty-two retries have partial counters totaling 6,382,161 tokens and
one lacks usable counts. All 23 lack fresh input counts, prices and added
evidence sizes. This lower bound includes cache and overlaps run totals.

Reproduce the event comparison with `scripts/sampo_flow.py --steps --inbox`
and UTC `--start` and `--end` at the specified hour on successive dates.
The private metrics-808 receipts used script revision 8747a09f on
a315b0e11a. The two JSON hashes begin c02dafdc1fc3 and 802ac1fca566.
Point-in-time fields change independently. At collection around 21:22 UTC
there were 3,650 open records and 907 visible inbox entries with overlap.
The open records included 1,643 captured, 1,444 planned, 215 active,
67 verifying, 250 blocked and 31 deferred.

## December 21 at 20:42 UTC · Comparable windows after four supervised returns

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

Reproduce with `python3 -BI scripts/sampo_flow.py --steps --inbox --start START --end END`.
Use half-open intervals starting on December 19 and
20 at 20:42 UTC with full timestamps, e.g. `2026-12-19T20:42:00Z`.
Use script 88f4cbdc and the a315b0e11a Sampo library. The local read-only
snapshot files in metrics-795, flow-20.json and flow-21.json, have SHA-256
prefixes 8a622068c5ba6eee and 3713deb917a73146. The checkout lacks live
state. Subsequent checks can change the join for the same interval.

Across 60 project spend rows, 59 record token detail. The latest window
covers 598 input, 401,319 output, 1,536,924 cache writes and 9,004,680
cache reads, totaling 10,943,521 tokens. One unpriced row leaves $1.6328
as partial recorded spend. No equivalent prior total is available.
Review costs may also appear in spend. Never sum these ledgers.

Open status counts total 3,652 including 31 deferred, 1,642 captured,
1,473 planned, 232 active, 204 blocked and 70 verifying. The 899 visible
inbox entries can overlap that inventory. An active status alone supplies
no evidence of a live worker.

## December 21 at 20:03 UTC · Two adjacent windows on the same definition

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

Use `python3 -BI scripts/sampo_flow.py --steps --inbox --start START --end END`
on the local Sampo state. Start on December 19 and December 20 at 20:03 UTC
respectively and end 24 hours later, excluding the endpoint. Use full UTC
timestamps such as `2026-12-19T20:03:00Z`. The read-only snapshots used
the live library at a315b0e11a and the reporting script from 022b61d8.
The metrics-769 receipts and operational ledger are local. The checkout alone
cannot reproduce them, and later status changes can affect live joins.

One duplicate finish affected December 21's count. The observed counts above
retain the historical refusal. The new regression checks the future behavior.
The earlier 19:02 snapshot used different endpoints.

## December 21 at 19:02 UTC · Supervised recovery and usage coverage

The local metrics-736 receipts were rechecked by SHA-256 on December 21.
The table transcribes their fields. These measurements are unverified
from the checkout alone. The event window ends at 19:02 UTC. Queue and
merge-cache fields are snapshots read shortly afterwards.

| Local JSON | SHA-256 prefix | Fields and values |
|---|---|---|
| flow-20.json | bcc08172bbb42efb | pressure.unmerged_cap 247 |
| flow-21.json | b4df91d6938c1da3 | pressure.unmerged_cap 205, spend.tokens 446453, spend.cache_read 300132 |
| flow-21.json | b4df91d6938c1da3 | inbox_now.visible 914, backlog_now.statuses total 3721 including 1593 planned |
| flow-21.json | b4df91d6938c1da3 | merge_cache_now.ahead 141, merge_cache_now.clean 84 |

A second extraction in metrics-737 for the same event window still had
205 refusals, 300,132 cache reads and 914 visible captures. Its queue
had already moved to 3,718 records and the clean count to 85. Keep the
first extraction for the snapshots in the 19:02 report.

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

Replay scripts/sampo_flow.py with --steps --inbox for the UTC intervals
19 to 20 and 20 to 21 December, all endpoints at 19:02. Include the first
instant and exclude the last. The local metrics-736 and metrics-737 receipts
compare a315b0e11a and the revised reporting script bc869ab2aa on read-only
state. Both returned identical close, runner, timing and error counts.
The raw receipts are host-local, so these counts remain unverified from
the checkout alone.
The added lane counts deduplicate task IDs separately for each stage.
The same task can occur in several stages. There was one verified close
in the 27 minutes after the supervised restart, out of two reported closes.
The builder had returned and its task had not closed.

## December 21 at 18:50 UTC · Complete admission and landing

Three isolated runs followed 21 lanes through the same default-batch test.
The Git counters include the commands Sampo launched directly. All three
runs verified that the fixture closed all 21 tasks. Each used 785 setup calls.

| Tree | Landing calls | Total calls | Elapsed seconds |
|---|---:|---:|---:|
| 2bcb44c0127b | 1,409 | 2,194 | 172.437 |
| 83d56c20a67f | 1,346 | 2,131 | 160.492 |
| 56c898e97af0 | 1,285 | 2,070 | 183.319 |

The last run used 8.80% fewer landing calls and took 6.31% longer than the
first. Host load varied. Repeat at fixed capacity with several alternating
runs before estimating elapsed savings. These fixtures contribute zero
production deliveries. The supervised throughput table below still applies.

## December 21 at 18:37 UTC · Controlled train comparison

The 21-lane live-mode fixture used private repositories, a synthetic home and
no network. Run the default-batch method of test_train.PipelineLanesTrainFirst.
The lane-cost and lane-after receipts record call counts by executable, Git
verb and caller. They exclude commands run by Git itself. On tree 2bcb44c0127b
the fixture had 785 setup starts and 1,409 landing starts. Tree 83d56c20a67f
had 785 and 1,346. All 21 lanes closed on both trees. No live brief changed.
See [the report](../REPORT.md) for the breakdown and comparison limits.

## December 21 at 17:58 UTC · Supervised throughput

| Sampo, 24 hours ending at 17:58 UTC | December 20 | December 21 |
|---|---:|---:|
| Verified closes / distinct closes | 16 / 23 | 33 / 34 |
| Timed tool p50 / p95, ms | 53 / 30,345 | 20 / 4,747 |
| Errors / timed steps | 24 / 1,866 (1.29%) | 10 / 3,010 (0.33%) |
| Broader tool failures / seconds | 35 / 1,258 | 28 / 775 |
| Worker launches / retries / stalled tasks | 0 / 0 / 0 | 0 / 0 / 0 |
| Retry rate / tokens per verified task | Unknown / unknown | Unknown / unknown |

Read-only replay from the original installation at 37d0d0821c. For days 20 and 21,
run `python3 -BI scripts/sampo_flow.py --steps --inbox --start START --end END`,
substituting UTC instants at 17:58 on the preceding day and the day named. The
first interval starts December 19. The original metrics-707 receipt is host-local.
Its aggregate counts and duration buckets remain unverified from this checkout
alone. The earlier 17:05 table uses different
cutoffs. The earliest tool record in the file predates both windows. Timing samples
depend on which work ran. The controller reported neither launches nor metered
task sessions, leaving retry and token rates without a usable denominator.

Since midnight, 13 of 14 closes had verification. At the snapshot, Sampo had 1,647
captured, 1,595 planned, 233 active, 138 blocked, 70 verifying and 26 deferred
briefs. There were no live workers in the census. All 900 visible inbox items had
a capture record. Of 140 ahead entries in the merge cache, 84 had clean checkouts.
Of these, 61 lacked returns, 13 had stale returns, nine had returns and one had a
review. None had current clean acceptance. No task status was changed by this audit.

## December 21 at 17:05 UTC · Supervised delivery after the reboot

| Sampo, 24 hours ending at 17:05 UTC | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified closes / distinct closes | 16 / 23 | 33 / 34 |
| Timed tool step p50 / p95, ms | 45 / 15,556 | 19 / 4,799 |
| Errors / timed tool steps | 30 / 2,804 (1.07%) | 11 / 3,069 (0.36%) |
| Broader failure records / total seconds | 46 / 1,428 | 29 / 776 |
| Recorded launches / retries / stalled tasks | 0 / 0 / 0 | 0 / 0 / 0 |
| Retry rate / tokens per verified task | Unknown / unknown | Unknown / unknown |

These are adjacent 24-hour windows with different work mixes. The earlier window starts
December 19 at 17:05 UTC. Use `python3 -BI scripts/sampo_flow.py --start START --end END --steps --inbox`
with UTC boundaries and the Sampo state only. The private metrics-691 receipt includes both
commands, aggregate flow and latency files, and the midnight cut. Tool timings exclude model
response time. Separate failure events can overlap timed errors. No matched builder sessions
means no denominator for retry rate or token cost. Zero observed launch stalls while builders
are held gives no evidence about unattended operation.

Since midnight UTC, 13 of 14 closes were verified. The snapshot has 3,708 open briefs
(1,647 captured, 1,594 planned, 233 active, 138 blocked, 70 verifying, 26 deferred).
All 900 visible inbox items have capture records. Capture does not prove delivery. The 84
clean work areas in a cache of 140 ahead entries have no current accepted clean candidate.
The 16:40 UTC merge comparison is an independent test of the Git inputs, described in REPORT.md.

## December 21 at 15:41 UTC · Release slots and supervised delivery

Two adjacent 24-hour windows end at 15:00 UTC. For each, run `python3 -BI scripts/sampo_flow.py --start START --end END --steps --inbox` on Sampo only. The separate timed-tool sample uses the same boundaries. See the private metrics-654 receipts including windows.sh and latency.py. Retries per launch and tokens per verified task are unknown. There were zero recorded launches in both windows.

| Measurement | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified closes / distinct closes | 16 / 23 | 33 / 34 |
| Timed tool p50 / p95, ms | 46 / 12,352 | 21 / 6,406 |
| Timed tool errors | 30 / 2,711 | 10 / 3,078 |
| Recorded retries / stalled tasks | 0 / 0 | 0 / 0 |
| Sum of verification tool durations, s | 3,683 | 5,628 |

The timed events cover tools only. Summed durations include work in parallel. The scheduler hold prevents an autonomous throughput estimate. The open cache at 15:00 included 3,705 entries and 898 visible inbox entries. Of 140 ahead tips, 84 applied cleanly. Review and acceptance still matter for each one.

At 15:18:28–15:19:36 UTC, 35 samples of kernel locks two seconds apart showed the release runner holding 5.94 of 12 occupied slots on average. Other holders included a post-close suite and the release wrapper. Both full runners requested priority. Their per-user CPU pool was the same. Different cache directories let both hold a full-suite lock. See slots-658-results for the sampling code and counts.

The scheduling comparison alternated the old and proposed settings four times each with separate cache homes in a private runtime. A release runner entered first. Each process used the real suite and class admission paths, with 120 fixed 45 ms waits in place of class bodies. Pool sizes were 12 and 14. See slots-666-results/pair.py and both/log. Median foreground duration fell from 981.1 to 571.5 ms. Median overlap fell from 889.1 ms to zero. Finishing both took 981.1 ms before and 1,083.0 ms after. These are contention measurements. A production run with the full test workload is still needed.

## December 21 at 15:00 UTC · Sampo acceptance rows

The read-only inventory at `37d0d0821c` used the 3,705 entries of Sampo's open brief cache. It checked that the cache and HEAD were unchanged and each brief kept its size and modification time. It found 1,645 captured, 1,593 planned, 233 active, 138 blocked, 70 verifying and 26 deferred. These labels do not count live agents or distinguish inbox visibility.

The scripts and row hashes are under `offline-128/queue-651-results`. Run criteria.py, selectors.py and lanes.py in sequence in an empty scratch directory for a new snapshot. The first counted 6,627 checkbox rows, 1,223 identical repetitions within 49 tasks, and 1,980 briefs without such rows. It counted 729 historical planning refusal lines. For 59 briefs one exact reason occurred at least three times, with 385 occurrences past the third across all repeated reasons. Input changes and past software versions can separate those events. This is a historical count, not a current retry rate.

A narrow scan of simple run.py criteria found 89 distinct task and selector pairs across 60 tasks where the top-level module file was absent from trunk. Of those pairs, 15 had the file on the task branch and 15 other pairs explicitly named the file in steps. Review the remaining 59 individually. Generated files, alternate runners and uncommitted changes are outside this analysis. File existence cannot establish execution.

## December 21 at 14:39 UTC · Factory checks and train replay

Each browser comparison used an isolated HOME, real Chromium, the same local fixture server, one test worker on CPUs 8 and 9 with a 169% quota, no cache and no external network. Run `python3 plugin/tests/run.py -j 1 --deadline 1800` with the selectors in the private `views-641-results/matrix/args`. The four methods cover nine views in nine looks at two sizes in two schemes. Compare their logs against `ready-643-results/matrix`. The two-method pair was a preliminary run and overlaps the four-method run.

| Isolated selection | Earlier wall / CPU seconds | Candidate wall / CPU seconds |
|---|---:|---:|
| 162 view checks | 96.6 / 64.1 | 24.4 / 36.9 |
| 324 view checks | 190.4 / 123.7 | 58.2 / 83.8 |
| Seven exam class setups, elapsed only | 4.518 | 0.379 |
| Real HookDelay before and after the setup change, elapsed only | 168.509 | 184.384 |

Each row is a single pair on a shared host. Four-method wall time fell 69.4% and CPU time fell 32.3%. The complete HookDelay comparison got slower despite removing 14 setup requests. No full-suite speedup is established.

In `carry-642-results` two real temporary Git lanes and a simulated overrun reproduced five pending test starts on two candidate trees. After the correction only the two whole candidates ran them. In `attempts-646-results` six alternating landings fell from six to four attempts. An intervening local change previously allowed a fourth run instead of three. The controls still run a new base and unknown inputs.

The Sampo-only history check pinned `37d0d0821c`, 22,134 commits and the selected fields of 807 open briefs with lane metadata. Of 41 unique named batch matches without a return, the diagnostic explained 39 using one graph read in 1.313 seconds. It correctly omitted T-10348 and T-13243, reverted in `7d5ae0d65e` and `6995e931ca`. See `nested-map-645/holds.tsv` for timestamp-sensitive evidence. These are review candidates only.

## December 21 at 14:18 UTC · Supervised work and release verification

The adjacent 24-hour windows end at 14:00 UTC on the dates shown. Use `python3 -BI scripts/sampo_flow.py --start <utc> --end <utc> --steps --inbox` on the Sampo state snapshot at `e90dd8eafe`. The private receipts are in `offline-128/metrics-631`, including the exact window arguments and latency calculation. The later release landed after this measurement.

| Measure | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified closes / all closes | 16 / 23 | 28 / 29 |
| Weak closes | 7 | 1 |
| Tool step p50 / p95, ms | 46 / 10,658 | 21 / 6,546 |
| Tool errors / observed steps | 30 / 2,674 (1.12%) | 8 / 3,017 (0.27%) |
| Recorded starts / retries / stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Retry rate per launch | Undefined | Undefined |
| Tokens per verified close | Unknown | Unknown |

The held builders produced no launch cohort. Tool steps do not measure model latency. A close can cover work started earlier. The snapshot showed 3,709 open items including 902 visible inbox entries. The merge cache reported 140 ahead and 84 clean, without establishing review or proof. At 500 verified closes per day the system would need 20.83 per hour. This supervised day delivered 1.17 per hour.

Native run `1221-1320` on tree `22dbeeb96790` exited zero in 2,532.5 seconds with 38,613 tests, 39 skips and 3 expected failures. It exceeded the 30-minute target by 732.5 seconds. Keep its verdict separate from the two earlier failed attempts and from subsequent trunk and candidate runs.

## December 21 at 14:00 UTC · Context selection on Sampo source

The query was `sampo graph pack "fix the calling card rank function in callcards" --budget 1500`. Two isolated shallow copies, one CPU at 65%, fresh private state, no task history from production, no model. One cold JSON request followed by warm text in each copy. The first copy used tree `8ab2f5885695`, the second `e9f7a4d7abc4`. Callcards ranked first both times. Its rank definition was absent before and present afterward. Printed output was 5,999 then 5,998 characters. The estimator uses four characters per token.

| Measurement | Before | After |
|---|---:|---:|
| Cold CLI wall seconds | 45.261 | 21.587 |
| Warm CLI wall seconds | 4.140 | 4.300 |
| Cold pack CPU seconds, fixed source | 28.1468 | 12.4328 |
| Warm pack CPU seconds, fixed source | 1.5550 | 1.6057 |
| Code links CPU seconds | 15.3122 | 1.3937 |
| Text links CPU seconds | 8.9713 | 7.2059 |

The separate CPU trial kept the first source snapshot fixed and loaded the candidate functions into its private runner. Hashes of all 122,733 sorted code links and all 411 text links matched. The graph contained 126,577 edges in both cases. Cold pack CPU fell 55.8% in one pair. The warm observations are slightly slower. No repeat distribution or cost reduction is established. The local records are in `intake-627-results/copied`, `outline-628-results/actual` and `timing-629-results/{before,trial,combined}`.

For the replay commands below, set `RECORDS` to the private records folder.

## December 21 at 13:00 UTC · Supervised delivery and billing

On Sampo `e90dd8eafe` run `python3 -BI scripts/sampo_flow.py --start START --end END --steps --inbox` for adjacent 24-hour windows ending at 13:00 UTC on each date. End times are exclusive. See `metrics-609/flow-{20,21}.json` and `windows.log` under the private records folder.

| Measure | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified closes / closes | 16 / 23 | 28 / 29 |
| Tool step p50 / p95 in ms | 46 / 10,360 | 22 / 7,027 |
| Errors / observed tool steps | 30 / 2,619 (1.15%) | 8 / 2,984 (0.27%) |
| Retries / starts | 0 / 0 | 0 / 0 |
| Stalled task IDs | 0 | 0 |
| Tokens per verified task | Unknown | Unknown |
| Summed seconds of tool steps at least 10 s | 9,723 | 16,103 |
| Of those seconds, shell checks and verification | 1,102 | 8,048 |

These windows have no launch cohort. Retry rates and autonomous completion times are undefined. Overlapping tool durations can exceed elapsed time. The 13:00 inventory has 3,707 open rows including 901 visible inbox captures. One close lacks the strong evidence used here.

For T-14762 replay the seven days ending December 21 at 11:56:01 UTC with the same 162 landings as the noon sample. The corrected per-model estimate of $1,833.590839 still priced all cache writes as five-minute writes. The same 35,732 replies include 28,478,593 one-hour cache writes across 13,595 replies. Charging that subset at twice input gives $1,895.517630, or $11.700726 per landing. An independent sum agrees within $0.00001. Choosing the largest observed copy changed zero counts or buckets in this window. See `price-608-results/paired.log`. These are price-table estimates. No savings are inferred.

### Additional verification measurements at 13:37 UTC

Native run `1221-1234` at the same tree as `1221-1148` ran 38,613 tests in 2,686.4 seconds, 60.6 seconds longer. Its 7,082 jobs consumed 19,855.6 CPU seconds and started Git 820,408 times. At unchanged CPU cost, a 30-minute check needs 11.03 effective cores on average. This run used 7.39. The two full attempts failed different classes. Neither earned credit. The 39 skips, three expected failures and one failing class are separate outcomes.

In the T-14285 synthetic split-review case, the longest brief dropped from 11,124 to 2,334 characters. The review model still needs the facts. In a separate local-deadline control the reservation consumed three seconds, leaving four seconds of a seven-second budget. Previously it still offered seven. A full seven-second wait went from one model call to zero. The model was simulated and no spending was measured.

## December 21 at 12:00 UTC · Supervised work and measurement error

Run `python3 -BI scripts/sampo_flow.py --start START --end END --steps --inbox` on Sampo at `e90dd8eafe` with the half-open UTC days ending at noon on December 20 and 21. The private receipts are `metrics-590/flow-{20,21}.json` and `latency-{20,21}.json`. The two windows have no autonomous launches or recorded worker sessions. Each verified count requires coverage of a unique closing task. The measured steps are tools with a recorded duration.

| Measure | Dec 20 | Dec 21 |
|---|---:|---:|
| Verified / closed | 16 / 23 | 28 / 29 |
| Tool p50 / p95 in ms | 46 / 10,086 | 22 / 7,224 |
| Failed tools | 30 / 2,569 (1.17%) | 8 / 2,943 (0.27%) |
| Readmissions / starts | 0 / 0 | 0 / 0 |
| Stalled task IDs | 0 | 0 |
| Tokens per verified task | Unknown | Unknown |
| Sum of step seconds for steps at least 10 s | 9,615 | 16,164 |
| Of those seconds, shell checks and verification | 1,041 | 8,109 |

The retry rate is undefined without starts. Long steps overlap and sum to more than elapsed time when work runs concurrently. The command grouping is a heuristic. Faster percentiles and fewer errors coexist with a much larger verification tail. The snapshot has 3,704 open status rows including 899 visible captures. From midnight to noon UTC on December 21, eight of nine closes had coverage. 89 first-parent commits arrived in that interval. These samples predate the current candidates.

### T-9657 · Cost corrections on one fixed sample

The seven days ending 11:56:01 UTC on December 21 used only Sampo transcripts and the repository's November 22 price table. `metrics-590/paired.py` applied both readers to the same rows. The 35,732 unique replies produced $1,838.657347 with the old allocation and $1,833.590839 at each message's own model price. An independent sum of token quantities times rates agreed within $0.00001. The nested timestamp and subagent fixes changed no rows on this sample. The initial moving read in `mixed.log` included four additional replies and is superseded by this bounded comparison.

In `observed.log`, `cost.per_lane` counted 162 distinct landed tasks, but its role-specific date index contained only 113. The previous all-in estimate divides by that subset, yielding $16.27. Using the full denominator with the old allocation gives $11.35. With both corrections the figure is $11.32. These are list-price estimates per landing, with no inference about billed dollars, verified output or model quality. Do not splice them into a series measured with the old divisor.

The original role reconstruction took 26.23 CPU seconds in its process. The lookup alone took 1.828 in `dates.log`, a 93% reduction on one read. It took 2.162 with pricing on the paired replay. The shared transcript read is additional. Recheck on the receiving tree with `python3 plugin/tests/run.py test_cost test_cost_allin`. Both modules passed together on `35b60a02d4` with 301 tests in 103.7 seconds, using 65.2 CPU seconds. See `bill-591-results/allcost/log`.

## December 21 at 11:23 UTC · Ten urgent briefs on one revision

All 339 distinct methods selected from 1,104 matches and 32 criteria have passing runs on `b6befd773b`. The distribution was 58 methods in the 202-test run, 237 additional methods, and the following five classes with 44 methods for T-14092. The full `test_serve` on the earlier `9a7f6e0faf` separately passed 807 tests across 107 classes with zero skips in 1,893.2 s. See `urgent-575-results/final.py` for the receipt audit and `restoresweep-567-results/allserve` for the entire module.

| Same 44 methods on b6befd773b | Jobs at once | CPU quota in cores | Wall seconds | CPU seconds | Six-worker launch |
|---|---:|---:|---:|---:|---|
| same574 | 2 | 0.42 | 173.0 | 65.4 | 6.188 s, failed |
| single574 | 1 | 0.42 | 181.1 | 63.8 | 6.088 s, failed |
| core574 | 1 | 1.00 | 109.1 | 67.9 | Below 6 s, passed |

One run per setting under varying host load. Only the concurrent job count changed between the first and second launcher. Only the CPU quota changed between the second and third. This does not establish a universal threshold or a production startup rate. The test simulates two two-second stages before each launch. These were isolated fixtures under the existing builder pause and no task was credited.

Two 32-sample observations of the native candidate check found the same mean of 11.97 occupied CPU slots. The runner held 0.66 of them at 10:36:50–10:37:52 UTC with a priority gate present throughout and 7.78 at 11:11:30–11:12:32 with no priority gate. See `restoresweep-567-results/slots.log` and `slots2.log`. A requested concurrency of 12 never guaranteed 12 workers.

## December 21 at 11:05 UTC · Python caller search

Two controls failed on `b6befd773b`. The checker accepted an omitted definition after the call list filled and counted repeated calls on a line only once. `769bca5762` rejected both. A multiline import pointed to the first line of the statement, losing a real reference. Its new test failed on `7d8eecaf98` and passed on `8428733500` along with 22 other tests.

| Isolated checker, Python 3.14.10 | Before single pass | After |
|---|---:|---:|
| Commit | `769bca5762` | `7d8eecaf98` |
| Token scans per 12 files | 24 | 12 |
| Median checker CPU per 12 files | 15.964 ms | 5.026 ms |

In `callers-577-results`, `bench.sh double 24` and `bench.sh single 12` ran `measure.py` in the corresponding private checkouts. Each used twelve in-memory Python modules of 201 lines with 50 unrelated definitions and one real call per module. Exclude one warm-up and take the median of five process CPU measurements. The 68.5% reduction covers the checker only. No filesystem search, model tokens, end-to-end builder work or deployment was measured.

The separate `urgent-575-results/allocation.tsv` selected 339 distinct methods for 1,104 matches across 32 criteria on ten urgent Sampo briefs. On `b6befd773b`, 58 were included in the earlier 202-test check. Another 237 passed in 417.1 seconds, using 150.1 CPU seconds with no skips. This accounts for nine briefs. The remaining 44 belong to T-14092 and were assigned to a separate `test_serve` run on `9a7f6e0faf`. Results on that tree cannot certify the later tree. None of these diagnostics closes a task.

## December 21 at 10:47 UTC · Card accuracy and usage evidence

The controlled replay in `outlinecheck-570-results` used copies of 23 Sampo library modules, 12 large Sampo tests and 15 synthetic Python files. Test fixtures enabled the existing opt-in route at 10% of one CPU with the same two-second generator timeout and 24,000-byte limit. Compare `samples-final.tsv` and `totals-final` on `9a7f6e0faf` and `b78723aa49`. The card sources in the combined private tree `483b7cf3f2` matched the tested files. Count a complete result only if all qualified names and ranges match.

| Outcome | Before | After |
|---|---:|---:|
| Complete library outlines | 22/23 | 23/23 |
| Complete large test outlines | 0/12 | 7/12 |
| Complete synthetic outlines | 8/15 | 14/15 |
| Complete total | 30/50 | 44/50 |
| Size fallback / timeout / checker disagreement | 17 / 2 / 1 | 6 / 0 / 0 |
| JSON bytes for the same 30 complete responses | 390,224 | 77,262 |

The first corrected run had five oversized responses and one timeout. Its repeat had six oversized responses. Both had 44 complete responses. Throttling affects timeouts. The 80.2% decrease in serialized bytes on shared successes measures internal payloads only.

The retrospective `scripts/sampo_card_day.py --state STATE --day YYYY-MM-DD --end-byte 361104382` used a bounded 32 MiB suffix and the same ledger tail digest for both days, with records before and after each UTC day and zero skipped rows. See `splitproof-571-results/days`.

| December UTC | Matched builder sessions | Tasks touched | Tasks offered a card | Distinct task and card pairs | Repeated offers |
|---|---:|---:|---:|---:|---:|
| 16 | 17 | 14 | 13 | 16 | 0 |
| 17 | 16 | 9 | 7 | 8 | 0 |

A note can be offered during a test without an edit. Touches and offers are different populations. Dividing these counts cannot establish coverage. The sample lacks historical library matches, delivered section receipts and paired outline outcomes.

## December 21 at 10:38 UTC · Inherited checks and release contention

At `0cd15d62ef`, `splitproof-571-results/read.sh sample` compared fresh discovery with and without the optional child check. The recorded run used the 103 open IDs in `status-551-results/briefs.tsv`, the earlier queue and effective wait flags, and the Sampo project's regular `run.require-proof` marker. Every selected task's ID, status and file stamp remained stable, as did the open index. Membership is historical. The script made no assignments, ran no acceptance commands and wrote no task evidence.

| Cohort | IDs before → after | Criterion rows | Method references | Distinct methods |
|---|---:|---:|---:|---:|
| Open sample | 103 → 96 | 129 → 119 | 1,078 → 838 | 698 → 698 |
| Queue subset | 32 → 25 | 48 → 38 | 435 → 195 | 279 → 177 |
| Queue subset with no effective wait | 10 → 3 | 17 → 7 | 268 → 28 | 130 → 28 |

On the ten-task subset, excluding seven briefs saved 102 distinct methods in the proposed selection (78.5%). They overlap fully with other work across the full sample, which still needs 121 selectors. These are selection sizes. CPU, token and delivery savings require separate observation. Run `python3 scripts/sampo_queue_checks.py SNAPSHOT --scope open --require-child-check --task T-13601` on a read-only snapshot for an individual report. With `--scope batch-groups` supply host IDs. The JSON maps each excluded host to the affected IDs in `missing_child_checks`.

At 10:36:50–10:37:52 UTC the standalone native release check held zero CPU slots in 11 of 32 two-second samples and one slot in 21. A priority gate waited throughout. Mean total held slots were 11.97. The run requested 12 workers. The pool's priority rule and concurrent demand limited its progress. The short sample in `restoresweep-567-results/slots.log` cannot predict wall time for the entire suite.

## December 21 at 10:04 UTC · Partial diagnostic replay

Private checkout `ec9511094e` used the same 121 selectors as the previous costed plan. Job and method counts differ because a job can run a class. All checks ran serially with fresh state, no cached credits and no network. See `partial-543-results` in the private records.

| Run | Tests | Jobs | CPU seconds | Wall seconds | Outcome |
|---|---:|---:|---:|---:|---|
| complete, without Playwright | 698 | 106 | 29.33 | 78.2 | 4 skipped, partial |
| ram, with Chromium, only affected jobs | 7 | 4 | 13.72 | 22.0 | 0 skips, 0 failures |
| all, with Chromium, 86 process and thread slots | 698 | 106 | 40.36 | 99.1 | 1 browser crash |
| final, with Chromium, 168 slots | 698 | 106 | 40.35 | 105.2 | 0 skips, 0 failures or omitted jobs |

The initial fixture in `queue` lacked an object referenced outside the sandbox. A self-contained checkout fixed that error. A browser page also crashed in `browser` before any board content loaded. The 86-slot standalone Chromium probe logged two thread creation errors. The 168-slot probe logged none. The last two full batches used the same source, browser, private shared memory, 52% single-core quota and 1,850 MiB memory ceiling. One successful rerun cannot establish a zero flake rate.

`discover/log` identifies four partial jobs and five related briefs, T-5170, T-5173, T-5174, T-5177 and T-6782. The retry executed 691 fewer tests, 66% less CPU and 79% less wall time than the final full batch. The retry used a higher CPU quota of 66%. Compare the job sets directly. Timing differences include that quota change. A subset run never fills a prior receipt or validates the remaining methods.

## December 21 at 09:52 UTC · Costed queue diagnostics

The read-only index at 09:18 contained 3,701 open Sampo briefs. Of these, 864 resolved all named criteria, 300 resolved some, 558 resolved none and 1,979 had no commands. The 408,181 matched method references reduced to 28,615 distinct names. Among 839 fully named briefs without individual deadlines, the older local class profile lacked measurements for 103. The plan deferred those. A different set of 103 fit the 20-second class estimate. The snapshot includes held and batched items. It cannot determine who is eligible to start.

| Selection on one snapshot | Briefs | Methods | Classes | Prior class CPU estimate |
|---|---:|---:|---:|---:|
| Limit 180 methods | 98 | 179 | 94 | 506.514 s |
| Limit 700 methods | 236 | 700 | 226 | 1,141.061 s |
| Limit 700 methods and 10 estimated CPU seconds | 69 | 324 | 60 | 9.924 s |
| Limit 700 methods and 20 estimated CPU seconds | 103 | 698 | 106 | 19.779 s |

The selections cover different work. The last row saved 380 repeated references within that batch (1,078 to 698). On `5721b52c98` all 121 arguments matched fresh discovery. With one worker capped at 46% of one CPU, the runner took 75.4 seconds elapsed and 29.23 CPU seconds. Measured class time was 25.290 CPU seconds, 5.511 above the profile. Other runner work accounted for 3.940. The largest increase was 1.003 CPU seconds for `test_lane_land.HandCloseSelfUnits`. Four skips made the zero exit partial. No task credit or speedup follows from the comparison.

Reproduce with the [queue options](SAMPO_MAP.md) on a disposable checkout. See private results `economy-526-results/{collect,discover,proof}/log`, `throughput-537-results/{calibrate,match,queue}/log` and its `runner.json` and `measured.classes`. The first run on the previous source stopped for review after the harness metadata failure. The corrected run used identical selectors.

## December 21 at 09:00 UTC · Supervised windows and held review cost

Run `python3 -BI scripts/sampo_flow.py --start START --end END --steps --inbox` from `e90dd8eafe` for adjacent half-open UTC days ending at 09:00 on December 20 and 21. Receipts are in `metrics-519/{flow-20,flow-21,latency-20,latency-21}.json` in the private results. Both windows predate integration of the changes below.

| Metric | Earlier day | Later day |
|---|---:|---:|
| Verified / total task closes | 13 / 19 | 29 / 31 |
| Observed tool steps | 2,335 | 2,787 |
| Step p50 / p95 in ms | 46 / 7,441 | 30 / 11,102 |
| Tool errors / steps | 23 / 2,335 (0.99%) | 15 / 2,787 (0.54%) |
| Autonomous launches / retries / stalled | 0 / 0 / 0 | 0 / 0 / 0 |
| Retries per autonomous launch | undefined | undefined |
| Tokens per verified result | unknown | unknown |

Both windows had zero metered task sessions. Slow verification commands of at least ten seconds rose from 10 to 41. Their summed durations grew from 419 to 8,731 seconds. They can overlap. The later snapshot shows 897 inbox entries and a single conflict on a post-merge record.

T-13206 used 47 synthetic lanes, 48,000 pilot records and zero external calls. The ledger-only benchmark in `ledgerfast-518-results/bench.py` took median 274.86 versus 1.91 ms of CPU over seven warm reads, and 592.55 versus 244.20 ms on first read. Both held 16 tips, then 17 on an appended change request. The broader `train.py` test kept the same 16 requested changes and 31 other lanes awaiting review. Across five warm samples its median stall report fell from 1.855 to 0.826 seconds with the index. A subsequent single read of commit ID and time removed 47 of 451 warm Git calls. In a fresh three-pair comparison the latter edit alone moved median wall time from 1.0625 to 0.9711 seconds and CPU from 0.5350 to 0.4944. These figures measure the stall report alone.

## December 21 at 08:49 UTC · Queue diagnostics and startup context

The two queue runs on `46bd19f8ab` and `f8015d93fc` used the same 14 requests from 11 tasks at 25% of one core. One cold process each. The complete sorted report and selectors were byte-identical, with 181 methods and 16 selectors. See `discover-512-results/{bench.py,commands.json,before2/log,after2/log}`. Compare the selection phase only.

| Diagnostic | Before | After |
|---|---:|---:|
| Test modules loaded | 1,364 | 15 |
| CPU seconds | 7.3256 | 0.7627 |
| Elapsed seconds | 30.111 | 3.013 |
| Peak RSS in KiB | 340,544 | 136,096 |

A separate `native-506-results/logs/delivery` run on `c2d58e0dd9` covered 14 task records in 282 tests. All passed in 326.3 seconds, 127.4 CPU seconds. See `checkset-510-results/DELIVERY.md` for dependency order and limits. The unit of throughput remains a unique verified task on the receiving branch.

The `noteroom-509-results` replay over 1,024 synthetic starts measured 1,339 to 2,141 rows, 301.4 to 205.1 bytes per row and 676 to 732 first choices retained out of 732 feasible. Three starts lost lower-ranked rows. Total bytes grew 8.8% and characters grew 5.3%. This models only the startup lead section. Real note use, model tokens and answer quality remain unmeasured.

## December 21 at 08:35 UTC · One 21-lane train

Run `python3 plugin/tests/run.py -j 1 test_train.PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_as_one_train` in an isolated fixture. The two private runs used the same count-only instrumentation, one worker at 40% of one core and one express plus twenty ordinary synthetic lanes. Evidence lives in `profile-503-results/logs/{before,after}/{log,counts}`. Use `rank.py` there on each counts directory. The counter groups calls by operation and code location without recording argv.

| Sampo source | Git starts | Main checkout lookups | Of which disabled export | fm starts | CPU seconds | Wall seconds | Lanes landed |
|---|---:|---:|---:|---:|---:|---:|---:|
| `b6d33e7d10` | 2,336 | 273 | 63 | 88 | 38.0 | 97.2 | 21 |
| `6632b4b020` | 2,231 | 168 | 0 | 88 | 37.4 | 95.7 | 21 |

This removes 105 process starts per fixture, exactly five per lane. One pair under a concurrent release check cannot estimate a production latency distribution. No autonomous work, model usage or real task closures enter this comparison.

## December 21 at 08:10 UTC · Uncached release on tree `24e91f48602c`

Two independent checks failed differently. Neither is a passing full check. These times cannot establish a code speedup because the CPU allocation, split jobs, skips and filesystems differ.

| Check | Tests | Jobs | Wall seconds | Failed classes | Skips | Expected failures |
|---|---:|---:|---:|---:|---:|---:|
| Integration side checkout | 38,604 | 7,871 | 2,087 | 1 | 185 | 3 |
| Restricted uncached copy | 38,604 | 6,261 | 6,756 | 64 | 64 | 3 |

The second run requested four jobs at a 3.35-core cap. It used 16,065.45 CPU seconds. The jobs accounted for 16,025.4 seconds, or 99.75%. Per-class CPU p50 and p95 were 0.489 and 11.330 seconds across 5,836 classes. These are test costs. For agent step latency use the adjacent-day table below. The uncached run spawned 807,611 Git commands, 92,528 CLI calls and 15,887 hook processes. The arithmetic CPU floor at this quota is 4,796 seconds. Reaching 1,800 seconds at the same cost would require at least 8.93 fully utilized cores before scheduling and I/O.

The private evidence is in `release-429-results/logs/full` and `measure-487-results/{failed,errors,check.py}`. Run `python3 -BI measure-487-results/check.py 429` in the private evidence directory to read the stored receipt and compare 5,833 common classes. The total for those classes rose from 15,277.3 to 16,025.1 CPU seconds, with more real browser work in the later run. The biggest increase was 326.9 seconds for `test_live_page.Page`. No test result was reused to change the failed verdict.

The 64 groups reran unchanged in an isolated root with private terminals and a real trunk ref. Exit 0 covered 476 methods in 148.2 seconds. A verbose diagnostic accounted for 16 skips. One requires procfs in a no-proc fixture. Fifteen came from a Playwright build mismatch and include subtests. On the later private candidate, explicit Chromium selection exercised all six browser methods including the skipped profiles. Together with 13 script checks, 19 methods passed in 89.8 seconds, zero skips. See `cleanroom-492-results/logs/{replay,coverage}` and `compat-494-results/logs/actual`.

## December 21 at 07:13 UTC · Cost of incremental cache writes

The offline replay in `realcache-459-results/{old,new}.json` holds the reader and the recorded inputs fixed and varies only UnitMemo. Frozen source `b7161db404` supplied 337 classes, 336 with history, 1,339 records and 1,819 tracked blobs. Both variants produced the same tracked-value digest `1153f1b275d9` and zero reusable class matches. Neither reparsed any units on three warm reads.

| Measurement | Whole memo | Sharded memo |
| --- | ---: | ---: |
| Cold run, seconds | 43.982 | 45.460 |
| Median of three warm runs, seconds | 1.039 | 1.014 |
| Bytes rewritten over 12 synthetic single-blob additions after loading real history | 76,852,053 | 4,553,865 |

This cuts measured write bytes by 94.1% on those additions. One cold trial and three warm trials under contention do not establish a wall-time win. History matching dominates cold cost. The zero-hit sample gives no estimate of avoided test executions.

## December 21 at 06:40 UTC · Two supervised days and a cache experiment

Use `python3 -BI scripts/sampo_flow.py --start START --end END --steps --inbox` in Sampo. Compare consecutive half-open days ending at 06:40 UTC on December 20 and 21. The receipts are `metrics-454/flow-{20,21}.json` and `latency-{20,21}.json` on integration head `e90dd8eafe`. The second window ends before these private changes were released. Times are logged tool steps. The verified count excludes weak close records.

| Metric | Earlier 24 h | Later 24 h |
|---|---:|---:|
| Verified / total closes | 12 / 17 | 29 / 32 |
| Recorded steps | 2,257 | 2,801 |
| Step p50 / p95, ms | 46 / 6,039 | 32 / 12,594 |
| Tool errors / steps | 23 / 2,257 (1.02%) | 14 / 2,801 (0.50%) |
| Autonomous launches / retries / stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Retry rate per launch | undefined | undefined |
| Tokens per verified completion | unknown | unknown |

No task sessions reported spend. Manual retries are outside the launch metric. Steps taking at least 10 seconds rose from 84 to 165. Of those, commands classified as verification under the ordered shell-pattern rules grew from seven to 44, totaling 331 to 8,819 seconds. Finish commands added 455 and 2,682 seconds respectively. These are attributed durations and can overlap. The elapsed duration of the full release check comes from its own log.

**Unit cache trial.** `unitstore-450-results/bench.py` loaded the two UnitMemo implementations on 12,000 synthetic values. Each edit reopens the cache, reads every fifth entry, inserts one blob and saves. Both orders (old, new, new, old) recovered all 12,012 values. Twelve edits wrote 155,748,702 bytes before and 9,789,920 after, a 93.7% reduction. Mean CPU across the two 12-edit runs fell from 1.338 to 0.791 seconds (40.9%). A missing import in the harness invalidated the first attempt. The four complete observations are in `bench2.log`. This measures only parse metadata under single-blob updates.

## December 21 at 06:09 UTC · Verification cost and reproducibility

The uncached private gate on `bfe528b566` ran from 03:34:15 to 05:44:35 UTC. Its runner reported 38,559 tests, 450 skips, three expected failures, 63 failed jobs in 42 classes, 6,267 jobs total, 7,819.8 seconds elapsed and 15,347.3 CPU seconds. Exit 1. Git launched 802,693 times. The percentage waiting for a slot measures the time with at least one waiter. Other tests ran during that time.

Partition the 42 classes using `environment-422-results/groups` and the arguments in `release-401-results/logs/red426`. Of the 24 retested together, 19 passed with the corrected environment and source. Five still failed the tool ownership checks and passed with real file owners. Of the remaining 18, twelve involved browser or rendering fixtures, two required the native binary, two were the batch ancestry and option inventory checks, and two were cache recording and private-term checks. The partition counts triage groups. Several inputs changed together. Only the controlled reproductions establish individual causes. The local identity and state controls are in `gates-424-results/RESULTS.md`. The corrected browser, database, tooling and replay preflight ran 49 tests with one skip at `release-429-results/logs/browser431`. A preflight does not certify the full tree.

Run `python3 plugin/tests/run.py -j 2 --timeout 550 --deadline 1800 test_fast_equiv.Installer test_fast_equiv.Recorded` in a private copy with offline locked build inputs, test caching and joining disabled, and recorded split timings. Read the logs under the private records folder. Each row has 47 passes and two skips. No user transcripts were imported.

| Version and receipt | CPU ceiling | Jobs | Wall s | CPU s |
|---|---:|---:|---:|---:|
| `80d3021cea` · `native-427-results/logs/rustc` | 114% | 48 | 247.1 | 279.8 |
| Same with explicit shared target · `native-427-results/logs/shared` | 114% | 49 | 114.8 | 129.0 |
| `51dac753ca` · automatic private target · `native-433-results/logs/split` | 56% | 49 | 254.2 | 141.4 |

The explicit target trial saved 53.5% of wall time and 53.9% of CPU. The automatic run used a tighter limit alongside other verification. The job count also depends on learned timings. Treat the effect size as provisional. The temporary target was removed after exit.

In the held lane check, five of ten shape classes were already covered by the green module run. Their serial sum was 142.77 seconds in `records/shape416wide/times.json`. The other five totaled 31.80 seconds. The previous paths could repeat the first five or omit the last five. This is a selection change. The time sums are estimates for this fixture only.

## December 21 at 05:15 UTC · Adjacent supervised windows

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

The scheduler stayed held. Every verified close came from work outside the launch cohort. An absent launch denominator makes both launch rates undefined. Neither window has linked builder usage. Do not substitute a zero for missing tokens or turn these numbers into autonomous capacity.

Reproduce from the Sampo root with the reporting script at `61e129b8e1`. Set `FLOW` to its path and run `python3 -BI "$FLOW" --start 2026-12-20T05:15:00Z --end 2026-12-21T05:15:00Z --steps --inbox --tests --batches`. Shift both bounds back one day for the earlier window. The private records folder contains `metrics-405/flow-{20,21}.json` and `metrics-405/latency.py`. Both JSON results equal the earlier `-BEs` run in `metrics-404` at the same bounds. Fields ending in `_now` describe the snapshot at collection time, not the window end.

Error rates use failed timed tool rows over all timed tool rows. Counting separate failure events as well gives 37 and 27 records, with possible overlap. Both percentiles index sorted timed steps at the integer part of the quantile times the number of intervals. The local ledger and launch tests keep the same verification definition as the earlier windows below.

## December 21 at 04:00 UTC · Test cost by checkout and scope

For the 24 hours ending at 04:00 UTC, `scripts/sampo_flow.py` at private revision `ae1c497f99` read the primary Sampo checkout's retained CPU log with `--start 2026-12-20T04:00:00Z --end 2026-12-21T04:00:00Z --tests`. The window contains 843 entries, all labeled builder, no malformed rows and retained entries before the start. See `cost-360-results/day.json` under the recovery evidence directory. Provenance labels do not establish who launched a command.

| Test scope | Runs | Raw non-successes | CPU seconds | Share of CPU | Tests executed | Cached tests |
|---|---:|---:|---:|---:|---:|---:|
| All recorded | 843 | 474 | 536,307.08 | 100% | 989,126 | 236,380 |
| Whole suites | 21 | 11 | 353,236.90 | 65.86% | 802,909 | 0 |
| Selections | 822 | 463 | 183,070.18 | 34.14% | 186,217 | 236,380 |
| Hunk proof checkouts within selections | 479 | 363 | 113,753.28 | 21.21% | 101,199 | 89,418 |

Whole runs took 34,690 summed wall seconds on 21 distinct trees. A reversal is supposed to turn a passing test red. Hunk checkouts supplied 363 of 474 non-successes. These are runner outcomes before reruns or proof interpretation. Never use the raw percentage as the task error rate. This cohort overlaps the supervised delivery windows below and excludes the end of T-6673.

## December 21 at 03:15 UTC · Recovery windows with the scheduler held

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

At `e90dd8eafe`, run `python3 -BI scripts/sampo_flow.py --start 2026-12-20T03:15:00Z --end 2026-12-21T03:15:00Z --steps --inbox` and move both bounds one day earlier. Keep the same verification definition in both windows. See `metrics-340/flow-{20,21}.json` and `metrics-340/latency.py` in the private recovery directory. All verified closes lacked a worker start in their window. A zero count of observed active stalls under this hold says nothing about old open tasks. No worker session supplied token usage.

The wider tool failure log had 35 events totaling 652.098 s, then 18 totaling 787.381 s. Six finish refusals cost 388.368 s in the latter window. These counts have a different denominator from timed errors. Of the 167 long steps, 48 matched verification commands and 14 matched finish or proof commands. Their recorded durations summed to about 8,943 and 2,648 s respectively. Parallel durations can overlap. Commands were classified by pattern. The earlier snapshots below overlap these windows and should never be added to them.

## December 21 at 02:15 UTC · Supervised recovery on the combined source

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

At `01f0924449`, repeat `python3 -BI scripts/sampo_flow.py --start 2026-12-20T02:15:00Z --end 2026-12-21T02:15:00Z --steps --inbox` one day earlier as well. The private `series-321/flow-{20,21}.json` records use distinct verified closures with weak evidence excluded. The runner record was stale. Neither window had a task session, so no rate or cost can be estimated for autonomous workers. Step quantiles and error percentages use timed tool events only.

The broader tool log recorded 34 failures totaling 652.057 seconds in the first window and 19 totaling 787.422 in the second. Of the long steps, 3 and 45 respectively matched verification commands. Their combined durations were 207 and 8,862 seconds. An additional 88 long shell calls in the second window had no specific category. Concurrent durations overlap. See `series-321/latency.py` and `latency-{20,21}.json` for the grouping. The release verdict at 02:21 UTC came after this cutoff.

## December 21 at 00:20 UTC · Supervised recovery, prior to the second integration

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

At `66a11714ee`, run `python3 -BI scripts/sampo_flow.py --start 2026-12-20T00:20:00Z --end 2026-12-21T00:20:00Z --steps --inbox` and repeat one day earlier. Use the timed Sampo tool events as the denominator for latency and error rate. Each count of verified deliveries excludes weak closes. No workers started and the retained runner record was stale. Both cohorts lack worker usage, so the zero counts cannot measure autonomous retries, stalls, cost or speed.

The second window recorded 19 failed tool events with 821.4 seconds of aggregate duration, down in count from 34 but up from 609.4 seconds. This broader count also includes failure events outside the timed tool sample. Six refused finishes accounted for 388.4 seconds, and a single exit 1 for 383.1 seconds. In the ten-second tail, shell commands mentioning task finish or proof rose from 6 to 14, and commands matching common verification terms rose from 3 to 44. Another 91 long shell calls were unclassified in the latest window. These are text-based groupings. Duration can overlap and does not measure CPU. Private reproduction files are `series-276/flow-{20,21}.json`, `latency.py` and `latency-{20,21}.json`.

At collection, 3,692 Sampo records were open, including 882 visible inbox items. The 1,632 captured, 1,593 planned, 233 active, 138 blocked, 70 verifying and 26 deferred records include consolidated requests. Counting 1,068 member tasks with their 226 hosts yields 2,624 work units, of which 528 still have dependencies. The sole raw cycle is inside one host. Collapsing the members removes that cycle. A dependency-free unit may still need a plan, a reviewer or proof. See the private `records/gates270/rank.json` and `graph.json`.

### Cold routing under concurrent verification

The full-class check on `c952e74561` took 31.847 CPU seconds and 32.934 elapsed, over both limits. A profile then measured 33.56 CPU seconds including 8.26 in cyclic collection. The cache-only production change took 29.221 CPU and 30.162 elapsed. The final pair below used the same isolated harness, `bench142.py plain`, on the candidate first and the original second. Each process had fresh home and cache directories. The CPU allocation was capped at one core. Time excludes untimed class discovery. Background work varied, so the pair measures these runs only.

| Full scan of 5,803 classes | Original c952e74561 | Candidate 3398b5de80 |
|---|---:|---:|
| Cold CPU seconds | 32.267 | 24.709 |
| Cold elapsed seconds | 33.168 | 25.408 |
| Warm elapsed seconds | 0.573 | 0.518 |
| Classes routed to the local host | 579 | 579 |
| Independent tool decisions | 11,606 | 11,606 |

The two complete route files were byte-identical. The records are `plain279`, `both280`, `tree280`, `profile279` and `native280`. Fresh process timings do not measure model or task latency.

## December 20 at 23:45 UTC · Supervised delivery and the cost of T-6673

Measured at `1874eab2ef`. Run `python3 -BI scripts/sampo_flow.py --start 2026-12-19T23:45:00Z --end 2026-12-20T23:45:00Z --steps --inbox` and shift both dates back one day for the preceding window. Evidence is in the private handoff `series-260/flow-{19,20}.json`. The backlog is a point-in-time inventory. Shifting the window excludes some deliveries in the previous report.

| Metric for 24 hours ending at 23:45 UTC | Dec 19 | Dec 20 |
|---|---:|---:|
| Verified deliveries / distinct closes | 6 / 11 | 29 / 32 |
| Closes with weak evidence | 5 | 3 |
| Close attempts | 14 | 32 |
| Timed tool steps | 1,979 | 1,748 |
| Step p50 / p95 in milliseconds | 47 / 5,329 | 43 / 33,577 |
| Timed step errors | 21 (1.06%) | 11 (0.63%) |
| Worker starts / retries / observed stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Worker retry rate | Undefined | Undefined |
| Tokens per verified task | Unknown | Unknown |

All 35 verified deliveries occurred without worker launches in these windows. There were no task-session usage records and no observations of worker runtime. The launch-based stall measure misses supervised waits. A launch count of zero gives no evidence of unattended reliability. The released code does not yet demonstrate 500 verified deliveries per day. The verified count leaves a gap of 471 per day. On the same source revision, the [replayed sweep](LANE_REVIEW.md) filled 40 instead of 32 slots with runnable work. Those extra eight have no delivery credit.

The tool log tracks refused commands separately from timed step errors. In the later window six refused finishes consumed 388.4 s, one command exiting 1 consumed 383.1 s and two exiting 128 consumed 43.2 s. Five refused commands took 6.4 s. The remaining four entries together took 0.33 s. The earlier eight refused finishes consumed 526.8 s. These are summed durations across overlapping operations. Avoid adding them to elapsed task time or counting every refusal as a defect.

The snapshot includes 1,632 captured, 1,595 planned, 232 active, 138 blocked, 70 verifying and 26 deferred tasks. There were 882 captured tasks in the visible inbox. Counting the inbox again would inflate the 3,693 open records. See [the contract audit](LANE_REVIEW.md) for the deferred and consolidated work that earlier reports missed.

### One failed close

The T-6673 close started at 22:12:26 UTC and its last run ended at 22:51:05. The automatic check stopped after 14 detections, a surviving change and ten untried changes. The control and 15 reversals of the nine linked modules used 1,921.4 elapsed seconds, 12,849.66 CPU seconds, 10,186 test executions and 944,216 recorded Git starts. The 14 successful detections alone used 1,630.1 seconds. Across the 16 runs there were 1,278.5 seconds with a worker waiting for a slot. Other tests could run concurrently. Do not add that figure to elapsed time. Reproduce from `series-243/receipts247.py` while the run records are retained. The saved summary is `receipts247`.

### Controlled comparisons

On 14 recorded T-6673 reversals, six native classes ran with and without priority for literal filter-only criteria. Both versions selected the same jobs and reported the same failing class twice on each reversal. The inert case and restored controls stayed green. CPU dropped from 70.70 to 49.46 seconds (30.0%). Elapsed time dropped from 140.62 to 88.03 seconds (37.4%). See `records/native243{,del}/results.jsonl`. The older selections are historical examples. The live nine-module suite has a different workload.

Two guard classes ran 25 checks. Sharing one index inside the same run took 17.79 and 17.89 seconds in opposite orders, compared with 33.80 seconds originally. CPU fell from 21.97 to 11.56 and 11.62 seconds. Git starts stayed at 16. The runner change can require a new cold suite once.

### Repeated work inside a 21-lane train

The isolated test `test_train.PipelineLanesTrainFirst.test_live_default_batch_takes_one_express_and_twenty_ordinary_lanes_as_one_train` requires one train and all 21 lanes closed. `series-243/gitprobe249.py` copied the plugin to a temporary folder and counted Git launches from Python, keeping only command families and call sites. The first baseline included the independent test additions in 113. Production sources matched 1874eab2ef. The four repeats used 1874eab2ef as control.

| Measurement | Git starts | Elapsed seconds | CPU seconds |
|---|---:|---:|---:|
| Initial control | 7,950 | 83.47 | 70.85 |
| Review on demand | 7,425 | 89.63 | 75.62 |
| Two repeated controls, mean | 7,950 | 86.92 | 73.48 |
| Two repeated review runs, mean | 7,425 | 84.20 | 71.69 |
| Both close patches alone | 7,635 | 109.59 | 73.63 |
| All three changes | 7,110 | 86.18 | 73.17 |

The first review run got slower. In the four-run repeat the candidate ran first and last. Across all six runs the control averaged 85.77 seconds and the review patch 86.01. The close-only measurement used a tighter CPU limit. The all-three run used another core. Report the 840 fewer Git launches (10.6%, 40 per lane) and keep the whole-train latency result inconclusive. See `records/gitbase249`, `gitafter249`, `repeat249`, `gitcombo251` and `merge-250/profile.txt`.

A smaller paired test in `records/reviewbench249` made 63 stamped review decisions per run. It used a real temporary Git repository. Git starts fell from 567 to 126 and mean elapsed time from 1.172 seconds to 0.272. Both versions held a sensitive lane with no current audit, a dirty lane and a lane with changes requested.

## December 20 at 22:30 UTC · Supervised work and a historical proof replay

Use `python3 -BI scripts/sampo_flow.py --start 2026-12-19T22:30:00Z --end 2026-12-20T22:30:00Z --steps --inbox` on Sampo `1874eab2ef` and move both endpoints back one day for the comparison. The two half-open reports are `series-236/flow-{19,20}.json`. These update the earlier snapshot. The new patches remain on private branches.

| Day ending at 22:30 UTC | Dec 19 | Dec 20 |
|---|---:|---:|
| Verified deliveries / unique closes | 0 / 0 | 32 / 40 |
| Close attempts | 3 | 40 |
| Timed tool steps | 1,849 | 1,874 |
| Step p50 / p95 in milliseconds | 46 / 5,329 | 44 / 30,991 |
| Timed step errors | 18 (0.97%) | 13 (0.69%) |
| Worker starts / retries / observed stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Worker retry rate | Undefined | Undefined |
| Tokens per verified delivery | Unknown | Unknown |

The scheduler stayed held. No worker cohort exists for either day. Eight closes lack strong evidence. Sampo had 3,703 open records, including 882 visible inbox records. Do not add the overlapping totals. At the snapshot, zero pending check records and 70 verifying briefs measured different states. The separate failure stream counted six finish refusals costing 717.635 of 1,151.685 failure seconds. These are supervised results and cannot establish post-restart speed.

### Time spent selecting changes to reverse

`series-236/comparison.tsv` covers 13 actual Sampo briefs. Commit `1874eab2ef` supplied the same history and files for all selections. The proof implementation came from `0094f29fe6` then `abab4fbf3d`. The private replay used each task's recorded focus tree, its saved edit events and primary-checkout semantics. A preliminary linked-worktree fork-point run used the wrong base and is excluded. The harness stopped at the result of `_code_hunks`, before a scratch control or a reversal. It counted only Git calls going through the instrumented wrapper. CPU includes Python and its children. There was no model call.

| Across 13 selections | Earlier code | First selection after both patches | Second selection in the same invocation |
|---|---:|---:|---:|
| Total wall seconds | 409.091 | 327.451 | 20.968 |
| Total CPU seconds | 308.984 | 294.699 | 18.058 |
| Wall p50 / p95 seconds | 7.174 / 176.723 | 6.747 / 145.373 | 0.398 / 5.682 |
| Git calls / blame calls | 2,784 / 132 | 1,503 / 132 | 1,377 / 6 |
| Total changes / attributed / runnable | 10,032 / 135 / 125 | 10,032 / 135 / 125 | 10,032 / 135 / 125 |

Nearest-rank p95 is the maximum here. Every per-task digest matched across the three selections, including location, reversal and lines retained. The replay requests a second selection for each task. Only a close that widens its linked proof normally pays that cost. First reads ran on different logical CPUs under concurrent load. Five first reads consumed more CPU. The Git counts are reproducible. Treat the elapsed differences as observations.

### First-read outlier check

T-12527 consumed more CPU in the first comparison. On logical CPU 10, an old/new/new/old sequence averaged 36.377 seconds old and 41.350 new. The reverse-order follow-up went the other way. Across all eight reads the old mean was 39.800 seconds wall and 30.990 CPU. The new mean was 37.984 seconds wall and 29.595 CPU. The ranges overlap. All eight digests agree. The reverse-order trace shows the same eight blame requests after resolving HEAD to the pinned commit. The new version paid one extra Git read to resolve that commit. We found no repeatable slowdown from the code change and make no speed claim on this task alone. See `series-236/{paired,verification}` and `records/{abba241,baab242}`.

## December 20 at 22:15 UTC · Supervised delivery

On Sampo `1874eab2ef`, run `python3 -BI scripts/sampo_flow.py --start 2026-12-19T22:15:00Z --end 2026-12-20T22:15:00Z --steps --inbox` and subtract one day from both endpoints for the comparison. The half-open window reports are in `series-234/flow-{19,20}.json`. The previous snapshot overlaps these windows.

| Per day ending at 22:15 UTC | Dec 19 | Dec 20 |
|---|---:|---:|
| Verified deliveries / unique closes | 0 / 0 | 32 / 40 |
| Close attempts | 3 | 40 |
| Timed tool steps · p50 / p95 ms | 2,106 · 39 / 4,366 | 1,889 · 44 / 30,345 |
| Timed errors / steps | 18 / 2,106 (0.85%) | 13 / 1,889 (0.69%) |
| Worker launches / retries / observed stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Tokens per verified task / worker retry rate | Unknown / undefined | Unknown / undefined |

The scheduler stayed held. Eight closes lacked strong proof. The 3,703 open records included 1,639 captured, 1,598 planned, 232 active, 138 blocked, 70 verifying and 26 deferred. The 882 visible inbox items overlap those records. Stored active status does not show a live worker. The separate failure log attributed 717,635 of 1,151,685 ms to six finish refusals (62.3%). Its 21 events use a different denominator from the 13 timed errors above.

## December 20 at 21:45 UTC · Progress during the hold

Use `python3 -BI scripts/sampo_flow.py --start 2026-12-19T21:45:00Z --end 2026-12-20T21:45:00Z --steps --inbox` on the Sampo checkout at 221cf36a6f. Subtract one day from both endpoints for the comparison. Preserve the half-open windows. The files are in `series-227/flow-{19,20}.json`.

| Window ending 21:45 UTC | December 19 | December 20 |
|---|---:|---:|
| Verified deliveries / unique closes | 0 / 0 | 27 / 35 |
| Close attempts | 3 | 35 |
| Timed tool steps · p50 / p95 ms | 2,107 · 39 / 4,195 | 1,830 · 45 / 33,162 |
| Errors per timed step | 18 / 2,107 (0.85%) | 13 / 1,830 (0.71%) |
| Worker launches / retries / observed stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Tokens per verified task / retry rate | Unknown / undefined | Unknown / undefined |

No worker sessions supplied token coverage. Eight recent closes had weak evidence. The 27 were supervised and measure the integration team’s work on existing code. The current 3,706 open items include 1,638 captured, 1,601 planned, 233 active, 138 blocked, 70 verifying and 26 deferred. The 881 visible inbox entries overlap the open set. A two-day comparison with no worker launches cannot establish autonomous throughput or reliability.

## December 20 at 21:32 UTC · Supervised closes and checked reads

From Sampo at 221cf36a6f run `python3 -BI scripts/sampo_flow.py --start 2026-12-19T21:32:00Z --end 2026-12-20T21:32:00Z --steps --inbox` and subtract one day from both bounds. Evidence is under `series-225/flow-{19,20}.json`.

| Half-open day ending at 21:32 UTC | Dec 19 | Dec 20 |
|---|---:|---:|
| Verified / unique closes | 0 / 0 | 25 / 33 |
| Close attempts | 3 | 33 |
| Timed tool steps, p50 / p95 ms | 2,136 · 39 / 4,168 | 1,820 · 45 / 33,226 |
| Timed tool errors | 18 / 2,136 (0.84%) | 13 / 1,820 (0.71%) |
| Worker launches / retries / observed stalls | 0 / 0 / 0 | 0 / 0 / 0 |
| Worker retry rate and tokens per verified result | Unknown | Unknown |

There were no metered task sessions. All 25 verified closes were outside a worker launch cohort. The broader failure log recorded 20 failures costing 1,151.654 seconds in the newer window, including six finish refusals costing 717.635 seconds. Its event set differs from the timed-step population. Current status counts were 1,638 captured, 1,603 planned, 233 active, 138 blocked, 70 verifying and 26 deferred. The 881 visible inbox records overlap this population.

### Read-only card replays

The retained installation-wide calls contain 508 range reads, 92 outlines and 102 test searches. For those tools respectively 57, 50 and 43 old failure records carry no detailed status. Five more recent test searches timed out. No historical command replay can be reconstructed from class counts alone. The cases below are controlled synthetic tests.

| Task | Before | Candidate | Measurement |
|---|---:|---:|---|
| T-14513 | 60 / 100 | 100 / 100 | Exact heading and all requested lines. Reports with status facts rose from 97 to 100. Twenty initial line-set errors fell to zero. Median 200.36 to 200.82 ms under a 27% CPU allowance. |
| T-14512 | 22 / 30 | 30 / 30 | Correct bounded outlines. Two runs per arm in old, new, new, old order gave pooled p50 / p95 of 85 / 105 and 84 / 92 ms. An earlier single pass was slower on the candidate. |
| T-14515 | 12 / 23 | 23 / 23 | Correct discovery. Correct rejections rose from 2 / 4 to 4 / 4. The 1,440-reference query took 644.0 then 124.2 ms. The 75-file query took 844.7 then 320.3 ms. Across the valid set p50 rose from 81.8 to 98.1 ms and p95 fell from 644 to 320.3 ms. |

Use the evidence directory above, with sibling `series-224/matrix2.py`, `series-222/replay.py`, `series-223/replay.py` and `records/{before2x224,after2x224,outline225*,223-prewide,223-after}`. Test search child CPU fell from 1.9001 to 1.1288 seconds. No real timeout was reproduced. The [model benchmark](LOCAL_EVAL.md) measures a different outcome.

## December 20 at 21:24 UTC · Conflict replay

The installation’s `state/callcards/calls.jsonl` contains 31 conflict-resolve outcomes. The first 28 have classes only, with four passes, eight failures and 16 refusals. The next three carry status refused and consumed 5.242 seconds together. Four Sampo tool failures under project foreman-4a056f mention plugin paths. The events lack a shared call ID and the outcome rows omit inputs. Neither a protected-path count nor a stale-path count for those first 28 can be recovered from these records.

In `series-221`, replay_multi.py runs real confined cards with a fresh temporary repository per case. Cross zero, one or two earlier hunks with one or three target hunks and stable or edited target text. The edit inserts a different first conflict. Require exact output and an unchanged neighboring file. An edit based on the old scan is unsafe even if the card reports success. A stale result requires unchanged bytes, a fresh scan and a new choice with its own expected output.

| Same 12 synthetic scenarios | 0edf09000a | 45c3fd3f34 |
|---|---:|---:|
| Correct on the first stable call | 2 / 6 | 6 / 6 |
| Wrong stable-hunk writes | 2 | 0 |
| Writes based on an outdated scan | 5 | 0 |
| Generator failures | 3 | 0 |
| Changed inputs stopped, then correct after fresh review | 0 / 6 | 6 / 6 |
| Correct completed scenarios | 2 / 12 | 12 / 12 |

The new path made 18 writer calls, with 12 verified edits and six stale stops. These counts use a scripted review choice. They cannot establish a historical recovery rate, autonomous throughput or semantic merge quality. Separate replay.py used three protected outputs and one open control per build. Protected median latency fell from 81.77 to 1.53 ms and generator runs from three to zero. Both open controls applied correctly. Timings include cold startup and only three observations per protected group.

## December 20 at 21:00 UTC · T-9589 and the held scheduler

Use `python3 -B scripts/sampo_flow.py --start 2026-12-19T21:00:00Z --end 2026-12-20T21:00:00Z --steps --inbox` and shift both bounds back one day. Source was Sampo at `221cf36a6f`. Evidence is in `series-215/flow-{19,20}.json`.

| Half-open UTC day ending at 21:00 | Dec 19 | Dec 20 |
|---|---:|---:|
| Verified tasks / unique closes | 0 / 0 | 22 / 30 |
| Close attempts | 3 | 30 |
| Tool calls as step proxy | 2,135 | 1,924 |
| Tool p50 / p95 ms | 37 / 2,530 | 48 / 33,577 |
| Timed tool errors | 11 (0.52%) | 20 (1.04%) |
| Autonomous starts / observed stalls | 0 / 0 | 0 / 0 |
| Worker retries / rate | 0 / undefined | 0 / undefined |
| Tokens per verified task | unknown | unknown |

All 22 verified closures were outside an autonomous launch cohort. Eight other closes lacked strong evidence. No worker sessions were measured. An idle scheduler supplies no stall rate, model latency or capacity estimate. The longer tool tail includes human-supervised closes. The two failure event types totaled 23 events and 217.980 s in the earlier day, 29 and 1,211.791 s in the later day. Their durations may overlap.

The live close of T-9589 used 1,115.7 s and proved 9 of 9 pieces. The control ran 830 tests in 105.9 s. Nine reversals ran 4,243 tests in 781.4 s and used 3,943.98 CPU s. Three of the nine failed solely in a class named by the acceptance checks and consumed 2,878.27 CPU s (73.0% of reversal CPU). Run `series-215/receipts.py` while the native records are retained, or see the saved summary in `series-215/receipts`. The close log is `close/out/T-9589.finish`, lines 17–18 and 36.

### Controlled change in reversal order

In `series-215/reversal.py`, copy the candidate plugin, run one worker without test reuse and seed the same three class times from the Sampo timing history. Force the guest lookup in the audit path to return no range. The unchanged control ran all 67 tests in VerdictCache, Ablate and ConflictGuest and passed. Compare the normal longest-first order against literal acceptance checks first. Each run used the same mutation and worker limit.

| Outcome | Existing order | Patch 78 |
|---|---:|---:|
| Failed class twice | audit ConflictGuest | audit ConflictGuest |
| Runner reported tests | 67 | 20 |
| Wall seconds | 86.982 | 42.213 |
| CPU seconds | 72.527 | 36.636 |
| Git spawns | 3,346 | 1,040 |

The existing stop rule terminated both runs with exit 143 after confirmation. The second order left two classes explicitly unrun. The measured reductions were 51.5% wall time and 49.5% CPU time in one paired replay. The priority arm ran first. The observed live close used the old order and many more classes. No whole-close or autonomous speedup is inferred.

## December 20 · Local cost of selecting and closing tasks

On `221cf36a6f`, create 11,119 synthetic briefs with 3,712 open, warm both metadata indexes and name two existing IDs and one missing ID. Use a fixed empty landing history and a stubbed waiting list to isolate brief selection. For each run below, count calls to `core._read_brief` on a separate pass, then time nine passes on CPU 10 at a 90% quota. Both builds list the directory once per selection. Counts include indexed metadata reads.

| Path | Baseline reads | Patch 71 reads | Median ms before | Median ms after | Reduction |
|---|---:|---:|---:|---:|---:|
| `train._merged_lanes` | 11,119 | 2 | 131.547 | 22.975 | 82.5% |
| `train._keep_seen` | 11,119 | 2 | 134.720 | 21.548 | 84.0% |

In a separate Sampo worktree, four threads resolved the same pinned commit and looked up its actual merge history. Three cold trials cleared the per-process history before each start. On `221cf36a6f` they performed four log walks per trial. Patch 75 performed one. Both warm checks needed zero. Median wall time fell from 1.8312 to 0.5165 s (71.8%). Median Python CPU fell from 0.6440 to 0.1822 s, excluding child Git CPU. Maximum Python process high-water RSS across the runs fell from 288,376 to 181,336 KiB. The first results were collected during the live verification, with other work on the machine. Neither benchmark measures the complete pipeline.

The records are `named210before`, `named210after`, `hist208before` and `hist208after` in the records subfolder. The scripts are in `series-208`. See the [eleven-member review](LANE_REVIEW.md) for the distinct CLI exercise.

The native run `12795de3d7c6f1b5` ended at 20:38:54 UTC on code digest `6d38cd36b37dd635`, 38,299 tests across 5,813 classes, one failing class, none omitted, 1,662.7 s elapsed and 16,875.92 CPU s. `test_workers.RoutingSpeed` reported 30.271 wall and 27.5 CPU seconds. The live-map error on `22c6eaa244` did not recur. The native result for this run remains red.

## December 20 at 20:30 UTC · Adjacent days during the hold

Run `python3 -B scripts/sampo_flow.py --start 2026-12-19T20:30:00Z --end 2026-12-20T20:30:00Z --steps --inbox` and shift both bounds back a day for the comparison. These half-open UTC windows use one Sampo project and the same verified-delivery definition. Live inventory fields refer to the time of the read, around 20:35 UTC. Private fixtures and unmerged patches earn no deliveries.

| Metric | Dec 18–19 | Dec 19–20 |
|---|---:|---:|
| Verified deliveries / unique closes | 0 / 0 | 20 / 28 |
| Finish attempts | 3 | 28 |
| Timed tool calls, step proxy | 2,132 | 1,921 |
| p50 / p95 tool ms | 36 / 2,525 | 48 / 33,226 |
| Timed tool failures | 11 / 2,132 (0.52%) | 20 / 1,921 (1.04%) |
| Autonomous launches / observed stalls | 0 / 0 | 0 / 0 |
| Worker retries / rate | 0 / undefined | 0 / undefined |
| Tokens per verified task | unknown | unknown |

All 20 verified deliveries were outside the launch cohort. Eight closes had weak evidence. A held scheduler cannot establish a stall rate or sustained unattended throughput. No measured token rows covered task sessions. Tool calls include supervised recovery and do not measure inference latency.

Counting both tool failure event kinds separately from the timed-call denominator gives 23 events and 217.980 s in the first window, 29 and 1,211.791 s in the second. The nine recent finish refusals accounted for 766.797 s, about 63% of recorded failure time. Three exit-code-1 events cost another 383.652 s. Some event kinds can describe the same failed command. These are recorded durations, not unique wall time or recoverable savings.

The open index reported 3,712 tasks, comprising 1,637 captured, 1,606 planned, 235 active, 138 blocked, 70 verifying and 26 deferred. The 880 visible captures are a subset. The local merge cache at `221cf36a6f` lists 140 ahead and 84 clean applications. Its scope differs from the 168 task references in the lane inventory. A clean application says nothing about approval or completion.

## December 20 at 20:05 UTC · T-14700 checkout costs

Three paired checkouts of `22c6eaa244` ran on disk during native verification. One CPU was capped at 90%. The temporary repositories used Sampo's Git objects read-only. Pair order alternated. Both layouts retained the complete index. The smaller checkout skipped 17,764 paths under `.sampo/tasks`, `.sampo/archive` and `.sampo/research`. Sizes use allocated bytes from `du -s -B1`.

| Measure | Full | Less history |
|---|---:|---:|
| Checkout time, three-run median | 1.511 s | 0.575 s |
| Allocated bytes, median | 334,589,952 | 158,711,808 |
| First five ordinary status calls per checkout, pooled median | 63.85 ms | 151.94 ms |
| Read-only status after settling, median | 170.62 ms | 32.29 ms |
| Read-only tracked status after settling, median | 155.37 ms | 23.54 ms |
| Read-only diff against HEAD after settling, median | 153.44 ms | 23.46 ms |
| Layout, crash recovery, site, alias, cache and documentation tests | 81/81 | 81/81 |

The second status trial alternated full and sparse paths for 12 rounds per command with `git --no-optional-locks`, starting two seconds after creation. Early ordinary status calls regressed. The trials have different flags, checkout order and cache states. Compare layouts within a row. The three-pair experiment timed worktree registration through population, excluding creation of the temporary object store and setup of the synthetic commit. A private probe on `189a32c4c6` staged an unrelated change, merged an upstream edit to an omitted file and restored all paths with zero skipped entries and the local note intact. Shared settings stayed identical.

The additional layout excluding the entire mirror and site failed one of 20 tests. The full native suite has not run in an opted-in lane. No fleet savings or live launch speedup are credited. Raw measurements and scripts are in `series-204`. The logs are in the adjacent `records/{disk203,warmpair203,mergecandidate204,sparsewide204}` directories.

## December 20 at 19:50 UTC · T-14705 launch lock

The fixture exercised one serial launch with a stand-in worker on CPU 11 under concurrent suite load. It checked **1,310,720 tokens** from 2,048 synthetic transcripts (131,072 replies, 26,969,344 bytes) and **$1,200 simulated** in 120,000 ledger rows (10,800,000 bytes). Each run used one cold and two warm readings. The clock starts before the launch checks. Lock time measures only the interval while other writers must wait.

| Fixture | Cold lock, ms | Warm lock, ms | Cold elapsed, s | Warm elapsed, s |
|---|---:|---|---:|---|
| Original launch at `22c6eaa244` | 1,445.25 | 455.41, 378.06 | 1.446 | 0.456, 0.378 |
| First candidate run | 23.75 | 0.48, 0.28 | 2.299 | 0.538, 0.518 |
| Repeat | 25.42 | 0.34, 0.27 | 1.522 | 0.512, 0.491 |

Cold lock occupancy fell by over 98% in both runs. End-to-end latency increased in all six samples. This trade reduces contention during the read while adding cache validation. The small sample cannot establish a throughput gain or a 5-second timeout on real state. The old launch used the normal cost refresh path, which computed inline under the fixture’s no-background setting. Live refresh may run separately. A launch now requests a current size check before locking. No model, paid account or live task was used.

Source logs are `records/contract199bench{red,green,green2}/log`. Keep run order and cache state when comparing. The first candidate benchmark logged a fixture file-handle warning. The repeat closes the handle. See [the decisions](../DECISIONS.md) for changes, limits and rollback.

## December 20 at 19:29 UTC · T-14697, T-7666 and the cost of a 50-lane gate

The median gate for 50 isolated fixture lanes was **4.238 seconds**. The command took 6.934 seconds. These results measure coordination with a stand-in runner, including real Git integration on a small temporary repository. They exclude actual suite, inference and review costs.

| Run | Setup | Command | Gate | Assembly | Shape | Checks | Land |
|---|---:|---:|---:|---:|---:|---:|---:|
| fullgate196 | 12.523 | 6.831 | 4.196 | 2.156 | 0.162 | 1.829 | 0.273 |
| fullgate196b | 12.969 | 6.934 | 4.238 | 2.176 | 0.153 | 1.860 | 0.293 |
| fullgate196c | 13.778 | 7.316 | 4.431 | 2.344 | 0.178 | 1.857 | 0.283 |

All entries are seconds. Assembly, shape and checks are components of gate time. The gate also includes smoke and timing checks. The [receipts](../measurements/T-14697-train-50.json) contain the exact stages, two scan calls, omitted items, front-check counts, source revision and hashes. On `ffa15e90a8` I used `Train.scan_trunk` in `plugin/tests/test_lane_train.py`, populated all `train.LIVE_SCANS` modules, logged runner arguments and registered the fixture's gate as an explicit front check. I created independent lane commits changing x.py, y.py and 48 distinct Python files. I timed the one `lane train` call naming all 50 tasks. Each run retained all 50 file values and recorded one front check and both scan steps for 50 lanes with no unrun items. The full command includes the precheck and publication. Fixture setup is outside it. The native suite ran concurrently. The probe was restricted to CPU 11 at 90% and 896 MiB.

The initial setup `gate196` had no explicit front check and omitted 11 scans. It failed the measurement control and is excluded. The scripts and receipts are in `series-196/fullgate.py` and `../records/fullgate196{,b,c}/gate.json` relative to that directory. The conclusion for T-7666 is that assembly and check handling took most of the measured gate time. A production capacity estimate still needs actual suite and verification times.

## December 20 at 19:00 UTC · Two supervised days on the same measurement code

On `28bd52f5f9` run `python3 -B scripts/sampo_flow.py --start START --end END --steps --trees --contracts --inbox --batches`. Use adjacent boundaries on December 18, 19 and 20 at 19:00:00Z. Both runs read Sampo's records. The head stayed fixed. Inventory is current at collection (19:00 UTC). Local snapshots and the retained suite counter are in `window-189/{18.json,19.json,measure.py}`. The earlier 16:55 cutoff below is a separate rolling comparison. These windows overlap it.

| Metric | Ending Dec 19 | Ending Dec 20 |
|---|---:|---:|
| Verified deliveries per day | 3 | 20 |
| Unique closes / attempted IDs | 6 / 8 | 28 / 29 |
| Exclusions | 2 weak, 1 pending | 8 weak |
| Starts / verified in launch cohort | 0 / 0 | 0 / 0 |
| Timed tool steps p50 / p95 | 35 ms / 1.242 s | 51 ms / 35.462 s |
| Errors / timed steps | 8 / 2,045 (0.391%) | 23 / 1,883 (1.221%) |
| Retries per launch | undefined (0 / 0) | undefined (0 / 0) |
| Stalled task IDs observed | 0 | 0 |
| Tokens per close or verified delivery | unknown | unknown |
| Whole-suite records / successful | 15 / 5 | 13 / 7 |
| Median suite duration | 3,483.5 s | 1,654.6 s |
| Total CPU seconds / on red runs | 228,711.78 / 153,297.40 | 218,501.52 / 96,077.33 |

The error numerator counts timed `tool` rows only. Including separate failure events gives 20 events costing 175.964 seconds, then 32 costing 1,253.807 seconds. In the latter window ten refused finishes consumed 807.416 seconds (64.4%), three exit-1 events 383.652 seconds and one exit-128 event 43.180 seconds. No worker runtime or attributable task spend was recorded. The hold means no valid model latency, retry ratio, token cost or capacity estimate from launches.

All 28 retained `whole` records also carry `partial=true`. The last, `b6f1c43af695611b`, records 38,271 checks in 1,808.3 seconds with zero classes failed or omitted. Median suite time fell 52.5% across different candidate loads. CPU consumed fell 4.5%. At the newer median and 80% availability a single verifier requires at least 12 distinct verified deliveries per passing batch to reach 500/day if every batch passes, or 23 at 7/13 green. The lower bound is `ceil(500 × 1654.6 / (86400 × 0.8 × pass_fraction))`. It omits per-task verification time, review and all other overhead.

The 3,711 records comprise 1,637 captured, 1,606 planned, 234 active, 138 blocked, 70 verifying and 26 deferred. Active is a brief state. The live worker census was empty. The 880 visible captures and 168 unmerged branches overlap the backlog. Of those branches, 66 lack returns, 44 need changes, 10 have stale returns, 26 are outside the index, 17 are unbound, 1 has mismatched acceptance and 4 have returned. The merge cache recorded 84 cleanly applicable changes and zero accepted clean candidates. Count fresh reviews on exact tips before scheduling a train.

### Inventory reconciliation at 19:02 UTC

The December 19 17:23 UTC private inventory had 3,703 task records at `909833ee8c`. A read-only join at `28bd52f5f9` found 23 added IDs (14 captured and 9 planned), 15 absent from the open set (all now marked done by the live or archived brief), and two active IDs now verifying (T-7318 and T-9983). The arithmetic is 3,703 + 23 − 15 = 3,711. Completion labels alone give no additional verified credit. Every one of the 168 unmerged `refs/heads/foreman/T-*` names and Git object IDs still matched. This comparison excludes other refs, working files and checkouts. Use `window-189/delta.py` from the primary repository with the old local inventory to reproduce `delta.tsv`. The original inventory remains intact.

## December 20 at 18:41 UTC · Verification workload on the frozen trunk

The integration owner reported 38,271 checks passed in 1,808 seconds on `28bd52f5f9` (coordination note `c2a-91.md`). The comparison below is an isolated dry selection on that commit and the twelve-patch candidate `344de7be8e`. Task briefs, task start objects and the project history were matched. All candidate changes in the first 16 tasks were then independently reversed in temporary copies with a passing control. The later slot and enrollment review changes are reported separately.

| Group | Original reversals | Candidate | Isolated assertions | Isolated runtime errors | Joint failures | Invalid |
|---|---:|---:|---:|---:|---:|---:|
| T-14679, 14680, 14681, 12707, 14667, 10279, 10830, 12527 | 190 | 89 | 50 | 36 | 3 | 0 |
| T-14677, 14678, 14668, 14108, 6673, 6710, 11128, 14296 | 128 | 114 | 56 | 54 | 3 | 1 |
| Combined, 16 tasks | 318 | 203 | 106 | 90 | 6 | 1 |
| T-5050 | 967 | 967 | — | — | — | — |

Selection fell 53.2% for the first eight and 36.2% for all 16, or 8.9% across the 17 including T-5050 (1,285 to 1,170). Schedule time depends on the cost and failure mode of each check. A joint failure reverses neighboring lines to retain valid Python, so it cannot identify the effect of one line. An invalid reversal never counted as evidence. The one here restored a loop-only statement inside a helper. The 967 library reversals were listed only. T-5050's executable test runner falls outside the gate's usual code path.

For the exact selectors and logs see `evidence-181/{COUNTS.tsv,DRY-RUN.tsv}`, superseding the first 109 results in `series-176`. The scripts are in `batch-175`. Run `python3 -BI catalog181.py` there to check the local evidence without repeating mutations or running a shared test. The fixture homes are disposable. Patch payloads and logs remain in the private coordination folder. The latest measured delivery windows below still end at 16:55 UTC.

## December 20 at 17:55 UTC · Final selection on the captured tree

| Task | Initial code reversals | With 33 and 34 | With 36 | Failed assertions | Runtime errors during tests |
|---|---:|---:|---:|---:|---:|
| T-6673 | 680 | 30 | 21 | 10 | 11 |
| T-6710 | 2,041 | 4 | 4 | 2 | 2 |

The new T-6673 membership is exactly the prior one minus indices 10, 17, 22–24 and 27–30. The sync commits were `01b9b2451e` (T-6807), `b62b9fa20e` (T-9133), `27031e51d4` (T-6681) and `72cfcb08b5` (T-6659). All retained candidate descriptions, original text and neighboring line selections match. Two T-6673 candidates still require a whole-block reversal. The cache-upgrade test caught index 19. Existing planning-card and lease tests caught indices 3, 11 and 12.

Check `probes-163/{provenance173.json,lane173.log}` and run `python3 -BI "$RECORDS"/supplement-173/check.py` from the local assistant coordination directory. The script checks each intact control, compares mutated file hashes and ignores syntax errors and fixture failures. The 25 private detections come from multiple selected runs. The index 17 import failure in the earlier 30 did not count. The set is small and selected. There is no projection from these results to a daily delivery rate.

## December 20 at 17:49 UTC · Combined checks and historical replays

The supervised delivery windows below remain the before and after measures. Private experiments provide no task credits.

| Check | Original | Candidate | Evidence |
|---|---:|---:|---|
| T-6710 proposed reversals | 2,041 | 4 | `probes-163/{group3,joint170}.log` at the same task digest and checkout |
| T-6673 proposed reversals | 680 | 30 | Same logs. The recognized landing changes the range start, from 3,071 to 3,081 total groups before selection |
| Combined list | 2,721 | 34 | Down 98.75% for this pair. No measured savings in total closure time |
| Compilable reversals on corrected series | Unknown | 34/34 | `history-170/reverse.log` with six split insertions, three shared blocks and 25 ordinary reversals |
| T-6710 selected reversals detected | Unknown | 4/4 | `records/target-6710-172` with two failed assertions, an unbound variable and a missing function |
| T-6673 selected reversals detected outside setup | 14/30 with the six new checks | 17/30 with two existing checks added | `records/{target,trial,base}-6673-172`. The intact fixtures passed. Twelve survivors and one import failure require disposition |

The reversal probes use source from `89d17cc157`, the eight test patches and the selection and reversal code from `c89a392070`. Each trial begins with the original file in a disposable copy. The T-6673 sets overlap at index 14. Count a given index at most once. The method-level test list may cover part of a whole task. The real close still needs full linked checks, independent proof and a fresh tree.

For the four modules requested by the integration owner, a private one-CPU run of `python3 -m unittest -v test_hunks test_workers test_run test_run_sigterm` on `4daf141c2c` plus fixture 32 passed **510/510 in 303.724 s**. The prior identical source and test diff failed only cold routing at 32.7 CPU and 32.846 wall seconds during a busy suite. See `records/{corrected-four165,final-four170}`. The rerun passed both original 30-second bounds. These are isolated module runs.

| Uninstrumented cold routing, 5,791 classes | Trial 1 CPU s | Trial 2 CPU s | Mean CPU s |
|---|---:|---:|---:|
| Current implementation | 13.9253 | 14.9805 | 14.4529 |
| Defer collection for one parse in a single-threaded process | 14.2428 | 13.6648 | 13.9538 |

Order was candidate, current, current, candidate on CPU 11 with a new home and cache each time. All 11,582 individual Cargo and browser answers were identical across `records/cold-{b171,a171,a2-171,b2-171}`. The mean difference of 3.45% changed sign between pairs. A prior instrumented comparison measured 30.4562 versus 18.0242 seconds as host load fell. That pair cannot isolate the change. Keep the current collector policy.

## December 20 · Verification experiments on `89d17cc157`

The delivery comparison below still uses the adjacent windows ending at 16:55 UTC. These later experiments ran on isolated copies. A candidate is a section of code selected for a reversal check. It is neither a task completion nor evidence that a test caught the change.

| Sampo task and metric | Before | After | Evidence |
|---|---:|---:|---|
| T-11128 reversals failing in test setup | 1/2 | 0/2 | `records/control-{old,new}164`. The public check now executes. One missing dependency and one failed assertion |
| T-14296 unnoticed reversals | 1/15 | 0/15 | `records/steward-{old,new}164`. The new test consumes a streamed ledger once |
| T-14677 exact reversals observed | 12/14 with six selected tests | 13/14 including the declared-verb check | `records/wired-{replay,declared}164`. An identical string survives |
| T-14678 optional-report reversals observed | No paired earlier sample | 6/6 targeted | `records/wired-render164`. Includes the output for one selected module |
| T-14728 one-slot parent | Two failures at 61.836 and 61.550 s | 10/10 tests in 14.595 s | `records/{claude-combined163,claude-four165,single-slot167}`. The first two times cover the single regression. The last covers the entire module |
| T-6710 proposed reversals | 2,041 | 14 then 4 | `probes-163/{group3,paired166,shift-166}.log`. Six files, 2,157 original groups. Full historical selection, no actual completion credit |

Under the private records folder, `probes-163/owners.py` reads recorded Sampo task text and edit events and uses a private Git index and objects. The current tree is fixed to `b7a21c318dba85067669ac0be58f1b9e75358106`. `queue-164/mutate.py` reruns a chosen test list after checking the untouched tree, then independently reverses each nominated group in a temporary source copy. The JSON records separate fixture, syntax and test failures. A failing process alone does not establish behavioral coverage.

The two later test batches covered different scopes. The `eco161/` diagnostic used a reduced in-process fixture for T-14108 and T-14668. Of 52 reversals, 26 failed assertions, 23 raised runtime errors, two produced invalid syntax and one restored an unused constant without affecting behavior. The standard fixtures passed 56 tests. Under `batch163/`, 16 targeted reversals for T-6673 and T-6710 produced nine assertion failures and seven missing dependencies. Nine narrower controls failed by assertion. These selected checks cannot establish coverage of the complete recorded changes.

## December 20 at 16:55 UTC · Adjacent supervised windows

On 88d062a8c9 run `python3 -B scripts/sampo_flow.py --start START --end END --steps --trees --contracts --inbox --batches`. Use boundaries on December 18, 19 and 20 at 16:55:00Z. Snapshots under `window-158/` are named for the starting date. Each 24-hour interval uses the same delivery rule, including current brief state, positive clean checks, strong evidence and no outstanding linked check debt.

| Metric | Ending Dec 19 | Ending Dec 20 |
|---|---:|---:|
| Verified deliveries per day | 3 | 16 |
| Unique closes / attempted task IDs | 6 / 7 | 23 / 26 |
| Started / verified from that cohort | 0 / 0 | 0 / 0 |
| Timed tool steps p50 / p95, ms | 34 / 3,199 | 45 / 14,726 |
| Timed errors / steps | 0 / 846 (0%) | 30 / 2,760 (1.087%) |
| Retry rate per launch | undefined (0 / 0) | undefined (0 / 0) |
| Stalled task IDs | 0 | 0 |
| Recorded tokens per close and per verified delivery | unknown | unknown |
| Whole-suite records / ok | 15 / 5 | 16 / 7 |
| Median whole-suite elapsed seconds | 3,483.5 | 1,618.5 |
| Total CPU seconds across those records | 240,327.98 | 257,283.31 |
| Of which on red runs | 161,146.82 | 142,603.89 |

The broader tool failure feed includes separate failure events. It rose from five events costing 1.164 seconds to 46 costing 1,427.934 seconds. The latter included 13 refused finishes costing 913.576 seconds, four exit-1 events costing 383.723 seconds, a 61.880-second timeout and 17 refused commands costing 24.526 seconds. No attributable task spend rows or scheduler launch denominator were available. A zero stall count under the hold says little about normal dispatch.

The test data comes from retained records in `a8ba6251713c6cfe.runs`, each selected by its end timestamp and whole-suite scope. All 31 carried partial=true. Six of nine recent red runs reported just one failed class. Median elapsed fell by 53.5%, while aggregate CPU rose by 7.1%. These were different candidates and loads, so the figures cannot isolate the effect of one repair. At 1,618.5 seconds per suite and 80% verifier availability, 500 deliveries need at least 12 distinct deliveries per green run even with zero red runs or diagnostic overhead. At a 7/16 pass fraction the lower bound rises to 27. A pass fraction for a day of repair work is not a forecast.

## December 19 at 19:09 UTC · Verification costs

Under the Sampo run cache `a8ba6251713c6cfe.runs/`, inspect `01797704284519956443-645799-w647aa214.json` and `01797706030250661098-2056906-w90eb9f13.json`. Both were partial and red. The former reported 38,100 tests, 5,800 classes, 1,628.7 wall and 15,955.39 CPU seconds. The latter reported 36,268 tests, 5,639 classes, 1,442.4 wall and 14,614.69 CPU seconds. They used different trees and neither provides a throughput comparison.

Cold test routing used the same class discovery as RoutingSpeed. Four separate interpreters, fresh cache per process, one logical CPU, 5,783 classes. The timer includes the first pass of Cargo-or-browser decisions after discovery. Compare both independent flags afterward. The records live in `~/.cache/claude-ops/coord/offline-128/records/`.

| Revision | Record | Cold CPU s | Cold wall s | Warm CPU s |
|---|---|---:|---:|---:|
| 11005a1c90 | route-before | 21.7540 | 21.8345 | 0.2754 |
| 43d1641cb9 | route-after | 13.4619 | 13.5064 | 0.2665 |
| 43d1641cb9 | route-after2 | 13.8426 | 13.8888 | 0.2678 |
| 11005a1c90 | route-before2 | 23.4143 | 23.5356 | 0.3943 |

All 576 home routes and the complete set of 11,566 flags agreed. The serialized class and flag tuples have SHA-256 `7f289574714b2319bfa288709363e9527b5de61905d6f4a5eeb38ac6d4eb1e16`. Two samples per revision estimate an 8.93 CPU-second saving per cold pass under concurrent host activity. The table measures patch 15 alone. The combined 15 and 16 passed the speed test as a separate check.

**Hook startup control.** In `records/import-conditions/log`, four groups of six interpreters imported `sampo.hooks` from the same private tree. The first import used 306–364 ms of CPU. Median CPU for the next five imports was 319.7, 11.3, 13.5 and 365.1 ms with bytecode writes disabled, private writable, private writable and disabled respectively. Each group began with a new private prefix. No hook was executed. The 797-selector launcher PID 3383306 inherited the disable flag at 19:08 UTC. The environment of the earlier red hook benchmark is unknown.

## December 19 at 18:21 UTC · Isolated measurements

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

The token ratios divide the window’s recorded token count by closes or verified deliveries. Day two had no project spend rows. A zero stall count during a dispatch hold gives little information about recovery during normal work. The section on adjacent days below lists the script, boundaries, exclusions and sample coverage.

At the observed 3,447.4 seconds per uncached suite, one serial verifier has room for about 25.1 full suites a day at continuous use, before diagnostics. Supporting 500 deliveries per day at that speed would require 20 distinct verified deliveries per suite at full use, or 25 at 80% use, even before extra checks and retries. These are lower bounds for that workload. Track delivered tasks divided by full runs, the number of still-uncovered modules and actual repeat CPU seconds. Never satisfy the ratio by counting closures with missing checks.

The 453-file and 503-file selections for T-10858 and T-11758 overlapped by 449 paths when measured at 17:22 UTC. Their 2,189 common class names accounted for 8,440.95 CPU seconds in the earlier full run. Four re-export names could not be attributed by class ID. That historical CPU cost cannot predict avoided wall time. These selections expire on a new revision or brief change.

| Bounded experiment at 3421f91db2 | Before | After |
|---|---|---|
| Same CPU slot acquired concurrently by login and headless runners | 2 processes | 1 process, second succeeds after release |
| Strict fresh train with two members and one follow-up check | Missing module proof | Both members recorded, reuse refused if a delivery changes |
| Git calls for one lost file among 24 lane edits | 98 | At most 7 |
| 900-second explicit hunk-test limit in the simulated clock | 300-second initial cap | 900 seconds available to each of two stages |
| Pytest digest check, direct isolated unittest | Skipped with system Python or the coverage wrapper | Passed with installed Sampo venv |

The [report](../REPORT.md) links the measurements to the tested patches and the cases that still require native runs. The fixtures did not change production throughput. Keep the original controller result, diagnostic recheck, current shared run and private experiments separate.

## December 19 UTC · Current release evidence

The native run 2f2474a51e345205 on 909833ee8c reported 38,100 tests in 5,800 classes with 1,339 verified modules. It recorded 3,447.4 wall seconds, 14,984.74 CPU seconds, no failed or unstarted classes, no cache uses, no joins and no admission stops. The result was green and partial. In `plugin/tests/run.py`, `partial_note` counts skipped tests and expected failures, and `verified_modules` excludes partial modules. The record does not establish how many individual tests passed. The module list lacked `test_callcards`. Peak group memory was 3,869 MiB in 1,963 samples. Minimum host memory available was 42,208 MiB. Maximum full ten-second memory pressure was 2.81% with no guard stop. The test and diagnostic workload ran from 16:08:41 to 17:14:44 UTC.

The original outer controller detected an external context change at exit. A second run verified all six diagnostics on the current context from 17:16:11 to 17:21:52. Doctor, roundtrip, 20-run hook benchmark, plugin tests, replay and workflow lint passed. It used the unchanged 1,929-byte operator file and the current 15,334-byte memory index. The 169 samples recorded 1,933 MiB peak group memory and no full pressure. See [the decision](../DECISIONS.md) for the preserved nonzero original exit. The adjacent delivery windows below remain the most recent measured task comparison.

## December 19 UTC · Second integration check

Run 4809 on fc0936854a executed 38,097 tests across 5,800 classes in 3,427.4 seconds with 14,884.26 CPU seconds. None were cached, joined or omitted. The single failure was a timeout waiting for the Sampo wrapper to exit. In 1,783 samples the group peaked at 3,800 MiB, the machine retained at least 42,546 MiB available and the ten-second full memory pressure reading stayed at zero. Compare [the release report](../REPORT.md) and the separate daily task metrics below. No workers were admitted during the comparison.

## December 19 UTC · The same installer selection under one guard

| Native check | Before (4794) | After (4797) |
|---|---:|---:|
| Revision | e286c0e8f5 | d57ab36a66 |
| Passing tests, jobs, parallel jobs | 96, 14, 2 | 96, 14, 2 |
| Wall, seconds | 92.8 | 36.0 |
| Peak group memory, MiB | 3,151 | 510 |
| Install group, seconds | 59 | 10 |
| ClosureReuse group, seconds | 87 | 33 |

Both ran `python3 -B plugin/tests/run.py test_setup test_run.ClosureReuse` at low priority, on the same two CPUs and in fresh private homes without network access. The two fixture launchers used the same script and kept a synthetic manifest and sentinel outside the per-case home. Both remained intact. The one changed file was `plugin/tests/test_setup.py`. Private evidence is in setup4794.load, setup4797.load and the corresponding green result folders in the isolated follow-up checkout. I saw 27 Python processes in a pre-fix sample, including detached index builders. During 53 half-second samples of the second run I saw no such builder. The second run used 61.2% less wall time and 83.8% less peak memory. This is one pair, sensitive to cache and machine state.

Run 4771 on abb6f08a94 stopped when full memory pressure over ten seconds rose from 4.31 to 7.88. At least 41,491 MiB remained available throughout its samples. Concurrent fixture 4793 had a smaller scope and also stopped. The later controlled pair demonstrates waste within the fixture. It cannot identify every source of host pressure.

## December 19 UTC · Adjacent days ending at 13:05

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

On abb6f08a94 I ran `sampo_flow.report(Path("state"), start, end, True, True, False, True, True, True)` with UTC boundaries on December 17, 18 and 19 at 13:05:00. Private aggregates flow4784-17 and flow4784-18 retain the original outputs. The retry rate is undefined with no launches. The runner snapshot was stale. Dispatch was held. There were no worker runtime samples. These are ledger days, with step latency measured across timed tools. They do not measure continuous uptime, inference latency or autonomous throughput.

The shared `runway.Deliveries` rule requires a current done brief, ordered close gate, positive count of clean checks, strong evidence and no outstanding linked test debt in the window. Of 42 and 7 distinct attempted closes, 39 and 6 reached done. Day one excludes two weak closes and one missing gate. Day two excludes two weak and one missing linked check. The 12:45:21 UTC linked suite event covered T-13054, T-8261 and T-14443, originally closed on December 18 at 19:16–19:35. All three now have zero uncovered clauses under `recall.meaning_unproven`. T-13054 retains an earlier meaning flag. On the first day 16 of the 36 had at least one uncovered clause at audit time. The metric counts passed recorded checks. It cannot establish every intended behavior.

The 35 earlier spend rows total 187,442 tokens, comprising 70 fresh input, 30,391 output, 74,205 cache reads and 82,776 cache writes. Only 11,910 were session-attributed. The recorded spend was $0.092. No project spend rows appeared on day two. Replaying the same intervals with 2e68b63150 changed the second token ratio from a misleading 0 to null. First-day totals and all delivery counts and latencies stayed identical. The ratios aggregate a whole project window, so they cannot price an individual change. The separate isolated inference samples below are outside this ledger.

The broader failure stream includes untimed-step categories. Day one recorded 67 events (813,591 ms). Counts and total ms by signature were expected answer 45/734,257, exit 1 7/78,275, refusal 2/516, exit 2 6/245, invalid 2/206, exit 128 3/54 and missing 2/38. Day two recorded five events (1,164 ms), split between exit 1 3/616, exit 128 1/405 and unknown 1/143. These are observed signatures, including expected responses. Avoid treating all of them as failed work or adding them to the timed-step errors.

The 13:05 snapshot has 3,703 open entries including 26 deferred. The contract view counts 3,677 excluding those 26. Of 866 visible inbox captures, only six have criteria. Git has 168 unmerged task heads, down one since the previous snapshot. The integration of T-8289's history did not resolve its review. Of the 168, 66 lack returns, 44 need changes, 26 are outside the open index, 17 are unbound, ten returns are stale, four returned and one has a mismatched acceptance. No automatic permission to land follows from these labels.

## December 19 UTC · Hook latency separately from task latency

Tests 4739 and 4737 launched SessionStart once in each of 20 separate scratch projects per revision using the guarded CPU allocation. The 19th ordered sample fell from 137.8 to 119.2 ms. The two medians were 129.95 and 110.75 ms. The repaired revision ran first. A paired comparison on identical incoming tasks, throughput under dispatch and token savings remain unmeasured. [The full table](../DECISIONS.md) includes the disk-backed two-core case and the standard benchmark. Keep the following delivery windows separate from these experiments.

## December 19 UTC · Queue integration and history reads

The private merge b447839975, tree d23671d3c02476a0ad9b133b4971dc9a10f0dd13, passed 117 tests in 241.2 s at 4698. At 09:50:13 UTC, 4699 passed 4,666 tests in 1,409.241 s on the same tree, with 428 selectors in one process. These checks overlap. The controller and child both returned zero. The release of f527c06d7e remains a separate check. Fourteen PNGs from 4627 retained valid headers, dimensions and chunk checksums. The relevant UI sources had no intervening change on that merge.

The 49 inventory rows with repeated criteria had 1,305 unchecked nonempty command positions after excluding full checks. There were 229 distinct commands counted within tasks, leaving 1,076 repeated positions. Execution in lanes.verify_at_head already shares a command result. The remaining work measured here is the subsequent test history analysis in lanes._unencoded_criteria.

| T-13178 history-only replay | Original | One lookup per exact command |
|---|---:|---:|
| Positions / command strings | 17 / 6 | 17 / 6 |
| Calls to Git for cat-file, show, log and blame | 51, 33, 24, 9 | 17, 11, 8, 3 |
| Total Git calls | 117 | 39 |
| Wall time in seconds | 25.711 | 8.596 |
| Missing proof numbers | 4, 5, 9–11, 15–17 | 4, 5, 9–11, 15–17 |

Replay the 17 command strings from `b.verify_cmds(unchecked=True)` at f527c06d7e. Give the history reader tuples of number, exact command and a null result, and count its Git calls. The comparison used the proposed function in memory, at 30% of one CPU, while the release and combined checks were active. No criterion ran and no eligibility was inferred. Calls dropped by 66.7%. The single ordered wall comparison includes cache warming and contention. Test 4710 covers repeated positive and negative lookups, fresh decisions on another invocation and a moved revision.

## December 19 UTC · Adjacent days ending at 09:10

These are overlapping updates of the earlier rolling analysis, using the same two adjacent, nonoverlapping UTC days within this comparison. Command in the Sampo checkout on 23b98f66d3 with scripts and plugin/lib on the import path and Python bytecode writes disabled.

```python
from pathlib import Path
import sampo_flow
for day in (17, 18):
    data = sampo_flow.report(Path("state"), f"2026-12-{day}T09:10:00Z",
                             f"2026-12-{day+1}T09:10:00Z", True, True, False, True, True, True)
```

| Observation per 24 hours | Ending Dec 18 | Ending Dec 19 |
|---|---:|---:|
| Unique verified deliveries / closes / attempts | 37 / 40 / 43 | 0 / 6 / 7 |
| Weak / pending linked checks | 3 / 0 | 2 / 4 |
| Step p50 / p95, ms | 28 / 2,118 | 30 / 1,405 |
| Recorded errors per step | 2 / 4,001 (0.050%) | 0 / 771 (0%) |
| Retries / launches | 0 / 0, undefined | 0 / 0, undefined |
| Stalls / recoveries | 0 / 0 | 0 / 0 |
| Recorded tokens / closes | 187,442 / 40 (4,686) | Unknown / 6 |
| Recorded tokens per verified delivery | 5,066 | Undefined |
| Recorded USD / usage rows | 0.092 / 35 | Unknown / 0 |

The earlier 35 rows contain 70 input, 30,391 output, 74,205 cache-read and 82,776 cache-write tokens. Only 11,910 tokens are assigned to tasks. These period ratios cannot price a worker. The second day has no usage rows. No launches, no worker runtime observations and a stale runner on both reads mean there is no controlled autonomous comparison. All 37 earlier verified deliveries were outside the launch cohort. See the private flow4679-17.json and flow4679-18.json records. The current backlog has 3,703 open records of which 26 are deferred. The batch view identifies 2,628 units and 227 parents. Of 866 inbox records, 860 lack any criterion. The live hold makes an unattended performance claim premature.

## December 19 UTC · Cost of seven failed releases

For each completed release attempt between Dec 18 at 22:01 UTC and Dec 19 at 09:01 UTC, I matched the native receipt and start and end digests to the pinned files using the tree_id method in plugin/tests/run.py. Elapsed time includes setup and all following checks. Failures count individual Python failures or name the later failed check.

| Run | Commit | Receipt | Tests | Failure | Suite seconds | Suite CPU seconds | Elapsed seconds |
|---|---|---|---:|---|---:|---:|---:|
| 4046 | 542f0709f4 | 2ff6540b7e251591 | 37,620 | 8 | 3,652.6 | 16,279.49 | 3,910 |
| 4204 | 1ff3ab19e6 | 6aff613a0cab7651 | 37,624 | 3 in two classes | 3,674.2 | 16,403.07 | 3,719 |
| 4304 | e8f6cb8a1d | 9f9931790c8d3ef7 | 37,626 | doctor | 3,571.6 | 15,352.37 | 3,803 |
| 4380 | e8f6cb8a1d | da3bc539e98bf2ff | 37,626 | 1 | 3,507.7 | 15,002.71 | 3,554 |
| 4441 | 18ffd0da58 | c32b12efbf0a5ea0 | 37,628 | SessionStart p95 152.9 ms against 150 | 3,441.2 | 14,936.76 | 3,706 |
| 4601 | f546b95ff1 | e82e781562c1c1d7 | 37,629 | 2 | 3,508.5 | 15,180.67 | 3,689 |
| 4641 | 23b98f66d3 | 2393c6ffbbd4ce26 | 37,630 | 2 | 3,483.5 | 15,149.10 | 3,660 |

The seven attempts used 26,041 elapsed seconds. Python took 24,839.3 seconds (95.4%) and 108,304.17 CPU seconds. The 263,383 executions include repeated tests. The two late refusals followed 7,012.8 seconds of successful Python checks. This is an upper bound on the time early diagnostics could save if they reproduced the same failures. All six checks remain mandatory on the actual candidate. The interrupted 4148 has no verdict and is excluded. Locate each release folder via gateN.path in the private Sampo flow scratch directory. Use run-once, the last timestamp in log, result.json and the named receipt to reproduce the totals.

## December 19 UTC · Held-run controls at 08:27

| Workload | Before | After |
|---|---|---|
| New duplicate-label examples in 4652 and 4653 | 8 failing subcases | 0 failures in 38 tests |
| Restart timing test with a hold at minute 0 and adoption at 89 | Task eligible at minute 90 | Ineligible at minute 90 and until a new interval and movement |
| Handoff checks in 4654 and 4655 | 4 failures in 13 tests | 13 passed |
| Entire test_parallel module at 4656 | No comparable earlier measurement | 84 passed in 212.0 seconds, 126.9 CPU seconds |

The restart tests use controlled clocks and local Git movement. Run 4643 completed on the preceding tree 2a618bcff6. Its 4,422 tests include the accounting cases and both timing corrections for the earlier release. These results add zero verified task completions. Keep the rolling production measurements separate.

## December 19 UTC · Isolated measurement at 07:39

On f4d0b69c23, the combined selection at 4604 passed 4,310 tests in 1,243.249 seconds. The six-module group for T-13599 and T-13600 passed 238 tests in 249.1 seconds at 4615. The distinct timed check at 4618 ran them in 251.9 seconds using 209.3 CPU seconds. Both were limited to one CPU. The group differs from the historical 229-test run. No throughput or speedup estimate follows from this comparison.

The T-6071 fixture supplies a review answer followed by a diagnostic with unrelated usage. The spend row previously recorded 333 inputs and 99 cache reads. After 28feeef8c6 it recorded 4 and 2, matching the answer and the review report. This measures accounting correctness. The fixture made no paid call and provides no estimate of actual savings.

## December 19 UTC · Focused checks during the hold

These results compare local fixtures. The two 24-hour windows below remain the delivery baseline. Neither a suite pass nor a benchmark is a task completion.

| Measurement | Before | After |
|---|---:|---:|
| Interactive session launches per group | 40 | 40 |
| Median wall time | 95.7 ms | 81.3 ms |
| Wall p95 | 111.4 ms | 98.5 ms |
| Sync operations in each of two measured repeat starts | 2 | 1 |
| Peak processes and threads in six isolated train checks | 50 | 14 |
| Passing tests under a 24-task cap on the two-case reproduction | 0 of 2 | 2 of 2 |

The session test uses bench_hooks._scratch_project and forty fresh plugin/hooks/hook SessionStart processes, followed by two profiled launches. See local4594 and local4597 in the release repair checkout. Runs 4586 through 4590 are in the queue repair checkout. The [decision log](../DECISIONS.md) separates control runs from official release evidence. Neither the original resource fault nor an autonomous speedup can be established by these comparisons.

## December 19 UTC · Rolling windows ending at 04:37

Using `sampo_flow.report(Path("state"), start, end, True, True, False, True, True, True)` on 18ffd0da58, I measured the two preceding 24-hour periods with endpoints at 04:37 UTC. See private data flow4529-17.json and flow4529-18.json. These overlap the 03:52 windows. Verified means one strong close per distinct task with linked obligations settled. There were no worker launches or worker runtime observations in either day. The 37 verified tasks came from earlier starts.

| Measure | Ending Dec 18 | Ending Dec 19 |
|---|---:|---:|
| Verified / unique closes / attempts | 37 / 40 / 42 | 0 / 6 / 8 |
| Weak / strong awaiting linked checks | 3 / 0 | 2 / 4 |
| Step p50 / p95 in ms | 32 / 1,049 | 24 / 4,680 |
| Recorded errors / steps | 2 / 2,811 (0.071%) | 0 / 1,980 (0%) |
| Readmissions per launch | 0 / 0, undefined | 0 / 0, undefined |
| Stalls / recoveries / unmatched launches | 0 / 0 / 0 | 0 / 0 / 0 |
| Input / output | 1,024 / 944,524 | 50 / 23,874 |
| Cache read / write | 21,252,903 / 3,652,877 | 59,477 / 56,210 |
| Total tokens / usage rows | 25,851,328 / 73 | 139,611 / 25 |
| Recorded tokens per close | 646,283 | 23,269 |
| Recorded tokens per verified delivery | 698,685 | Undefined |
| Recorded USD / missing usage / unpriced rows | 6.5511 / 0 / 0 | 0.0500 / 0 / 0 |

| Tool outcome | Earlier count / ms | Later count / ms |
|---|---:|---:|
| Expected answer | 10 / 72,569 | 35 / 661,688 |
| Exit 1 | 3 / 903 | 6 / 77,958 |
| Exit 128 | 1 / 8 | 3 / 451 |
| Refused | 2 / 516 | 0 / 0 |
| Invalid | 2 / 206 | 0 / 0 |
| Exit 2 | 5 / 203 | 1 / 42 |
| Missing | 2 / 36 | 2 / 38 |
| Unknown | 0 / 0 | 1 / 143 |
| Total | 25 / 74,441 | 48 / 740,320 |

These tool events have a different denominator from step errors. The expected-answer category alone took 89.4% of the later tool-failure duration. The class labels do not establish causality for the higher p95. Usage is recorded Sampo activity and cannot be interpreted as a bill for the recovery effort or as a price per newly launched task. The scheduler was held. Unobserved stalls and launch-to-delivery latency remain unknown.

## December 19 UTC · 03:52 rolling comparison

I ran `scripts/sampo_flow.py` via its `report(Path("state"), start, end, True, True, False, True, True, True)` function on foreman/build 18ffd0da58. Each interval is 24 hours starting at the previous day's indicated UTC time. The private outputs are flow4481-17.json and flow4481-18.json. Verification requires a strong close and clear linked checks. The retry proxy is a scheduler readmission event per launch. A readmission can refer to an earlier launch.

| Sampo metric | Ending Dec 18 at 03:52 | Ending Dec 19 at 03:52 |
|---|---:|---:|
| Distinct verified / done / close attempts | 36 / 41 / 44 | 1 / 7 / 9 |
| Strong / weak / missing close gate / pending linked | 37 / 3 / 1 / 1 | 5 / 2 / 0 / 4 |
| Unique starts / launch events / verified from these starts | 2 / 2 / 0 | 0 / 0 / 0 |
| Recorded step p50 / p95 ms | 47 / 2,385 | 24 / 2,196 |
| Step errors | 2 / 1,636 (0.122%) | 1 / 3,261 (0.031%) |
| Readmissions / launches | 1 / 2 (50%) | 0 / 0 (undefined) |
| Repeat launch count / launches | 0 / 2 | 0 / 0 (undefined) |
| Observed stalls / recoveries / unmatched launches | 0 / 1 / 1 | 0 / 0 / 0 |
| Recorded tokens / done | 1,236,632 | 23,741 |
| Recorded tokens / verified | 1,408,386 | 166,189 |
| Input / output | 2,106 / 1,605,440 | 60 / 27,969 |
| Cache read / write | 42,512,851 / 6,581,501 | 68,878 / 69,282 |
| Total tokens / rows / missing usage | 50,701,898 / 144 / 1 | 166,189 / 30 / 0 |
| Recorded USD / unpriced rows | 10.7001 / 1 | 0.0548 / 0 |

These rolling windows overlap the earlier 21:58 reports. Do not add them together. All verified finishes were for work started outside the measured launch cohort. The last window recorded no worker runtime. The zero stall count does not cover unobserved downtime. The runner was held during supervised repairs. Neither the reduced usage nor the smaller latency percentiles establishes a gain for the restarted pipeline. A fresh unattended day is still required.

## December 19 UTC · Small deterministic checks

| Fixture | Before | After |
|---|---:|---:|
| Eight ready lanes, four places, Git calls during grouping | 24 | 2 |
| Two simultaneous requests for one hold digest, Git reads | 2 | 1 |
| Lane documentation inspection, parser reads | 3 | 1 |
| New arrivals seen after overlapping a measurement | 0 / 2 | 2 / 2 |
| Misallocated planning slots with one held and one free candidate | 1 / 1 | 0 / 1 |

These are counts for the fixed inputs in 4445–4462. They do not imply the same change to wall time. [The decision record](../DECISIONS.md) gives the revision and test for each. The full native release and the private batch have different revisions and workloads.

## December 19 UTC · Release 4380

Native run da3bc539e98bf2ff on e8f6cb8a1d ran 37,626 tests across 5,768 classes in 3,507.7 s and 15,002.71 CPU s. One failed and zero were cut. The native partial flag was true. The only failed case was the first stop in test_exam.LanesKind's recovery drill. No following check was credited. The [decision record](../DECISIONS.md) separates the confirmed scheduling defect from the unknown cause of this failure. Until another launch cohort exists, use the adjacent 21:58 UTC windows below for throughput. A native suite test, a merge and a delivery count different things.

## December 19 UTC · Task index and pre-review fixture

At 02:37 UTC the private bench4431/results recorded two runs of hand4368b/MEASURE.py.txt. Each made 1,024 synthetic briefs, selected 60 lookups by a fixed stride and alternated a reconstruction of the older directory scan with the current index. The index already existed on both revisions. Times are milliseconds on CPU 0 with a 55% quota. Each run used a fresh temporary home.

| Version | Scan p50 / p95 | First indexed read | Warm index p50 / p95 | Missing tools refused before review |
|---|---:|---:|---:|---:|
| e8f6cb8a1d | 0.82028 / 1.36953 | 1.37008 | 0.00896 / 0.01321 | 1 / 2 |
| 67dd848bb5 | 0.85488 / 1.26207 | 1.05216 | 0.00895 / 0.01445 | 2 / 2 |

Both allowed all three available, quoted or setup-dependent commands. The difference was the missing program after a simple conjunction. No model or command was invoked for those decisions. These data measure one avoidable launch in five scripted cases. Actual spend avoided and the frequency of this situation in production remain unknown.

## December 19 UTC · Release environment

| Strict suite | Count | Failed tests | Suite wall s | CPU s | Following checks |
|---|---:|---:|---:|---:|---|
| 4204 on 1ff3ab19e6 | 37,624 | 3 | 3,674.2 | 16,403.07 | None |
| 4304 on e8f6cb8a1d | 37,626 | 0 | 3,571.6 | 15,352.37 | Doctor refused |

Native run 9f9931790c8d3ef7 in the Sampo run cache ended at 02:11:04 UTC. All 5,768 classes were scheduled. Zero classes failed or were cut and there were zero cache or join credits. Its partial flag is true. The receipt lists 1,337 verified modules, including aliases. Nineteen direct module names were absent from that list, including test_live_page and test_site_build. Individual skips or expected failures cannot establish task completion. Suite wall time was 102.6 seconds lower (2.8%) and CPU cost 1,050.70 seconds lower (6.4%) in this pair. Workload and contention differ.

The guarded run including diagnostics lasted 63 minutes 23 seconds, with 43,736 MiB minimum available host memory, 5,044 MiB peak scope use and maximum full memory pressure of 0.20% over ten seconds. The doctor result was 74 pass, 27 warn and one failure. Both missing files existed on the host. The actual inputs were 1,929 bytes for the global instructions and 14,880 for Sampo's memory index. The replay sample used 5,000 distinct command and Sampo working directory pairs from recent sessions, with 3,790 other locations omitted during selection. Its SHA-256 was 8a29fd472976f3bd19da2c86c4dbfca845b1ac3f7d11bb0d68ac3090687e8e3c. One pair overlapped the October baseline. That is insufficient evidence of broad compatibility.

## December 19 UTC · Exact test selection

I compared 7828146aaf and 3edf3ccc8b using the same low-priority 55% quota on CPU 0 during release 4304. The command was `python3 plugin/tests/run.py test_express_lane -k test_an_express_lane_parked_on_a_conflict_trains_alone_when_its_tip_moves_past_it`. Each run selected and passed one test with no cache, join or cut. Check 4348 also ran 20 brief controls. Check 4353 included 21 argument and discovery checks.

| Native invocation | Runs | Median wall seconds | Range | Median CPU seconds |
|---|---:|---:|---|---:|
| 4348 before | 20 | 32.3 | 30.4–34.0 | 17.52 |
| 4353 after | 3 | 20.8 | 19.8–21.2 | 11.39 |

Median wall time fell 35.6% and CPU time fell 35.0%. The small after sample measures one targeted command under load. It says nothing about full-suite speed, general agent latency or verified tasks per day.

## December 19 UTC · Integration and queue evidence

Unpublished recovery batch at c3725cdf73, tree 612abfd264e34a2df38b41920b23f0056229ba1b. Check 4278 ran 2,379 tests in 1,264.417 s. Two opt-in screenshot checks skipped. With the local screenshot flags visible to the actual test process and a temporary 220% CPU cap, 4288 passed 22 of 22 including both optional checks and inspected 14 PNGs. Neither the primary release nor live tasks received credit for this work. Avoid overlaps between browser benchmarks and image capture.

At e8f6cb8a1d the 4349 read-only comparison joined all 528 current Sampo briefs that were active, verifying or had a verify-existing disposition in the private inventory. The union overlaps. At least one signal was missing for 510. Only 18 matched the first-parent, accepted-tip, reviewed-tip, recorded verification, hand-close and other initial state filters, including T-10812 where independent review already identified a problem. These 18 require content review. They are not an upper bound on all ways to finish the queue. Within the 528, 373 still named a lane and 340 lacked an exact lane_verified match to the selected merge. No tasks changed.

T-10332 comparison 4337 counted only top-level Sampo sessions with the exact foreman or sampo-flow working directory, December 5 00:00 through December 19 00:00 UTC, end exclusive. Among 11 input files, three contained qualifying calls. The new patterns matched 1,891 of 19,455 distinct Bash tool IDs in three sessions. The scan read 4,687,600,457 bytes at about 16 MiB/s and skipped 1,017 long or unusable records. It used at most the first 2,000 command characters. No command text or tool returns were retained. This is a bounded comparison with incomplete coverage. The old figure of 13,563 used different patterns and wider project scope. Neither establishes 10,000 eligible Sampo calls. Private aggregate evidence lives at digest4306/count_4337.summary.

## December 19 UTC · Release 4204

At 1ff3ab19e6 the release ran from December 18 at 23:55:31 to December 19 at 00:57:30 UTC. Native run 6aff613a0cab7651 recorded 37,624 tests, zero cached, three failed tests in two classes, 3,674.2 s suite wall, 16,403.07 CPU s and 850,102 Git spawns. Over 1,842 samples minimum available memory was 44,556 MiB, peak scope usage 4,695 MiB and maximum ten-second full memory pressure 0.06%. No high-memory or OOM events occurred. The earlier 4148 stop had 3,177 high events in a separate scope with a 450 MiB threshold.

| Trial | Phone frames | Phone p95 ms | Pointer p95 ms |
|---|---:|---:|---:|
| Full release 4204 | 54 | 66.7 | 66.7 |
| Isolated 4292, CPUs 2–7 | 90 | 16.8 | 16.7 |
| Guard 4302, automatic physical core selection | 90 | 16.7 | 16.8 |

Alone with a six-CPU quota and the original wide affinity, trial 4291 still missed both limits at about 50 ms. The extra screenshot check near the end of 4204 might have competed for CPU. Its contribution is unknown. Trial 4302 ran 31 tests in 11.466 s, zero skips. The timed cases used a real browser and the same assertions. These are fixture timings. There were no new production task steps, tokens or deliveries to compare.

## December 19 UTC · Separating application pressure from host capacity

Release 4148 recorded 1,087 samples over 36 min 35 s beginning December 18 at 23:17:29 UTC. Minimum host available was 44,636 MiB. Peak release scope usage was 4,817 MiB. At 23:54:02 and 23:54:04 the system full 10-second PSI read 3.25% and 3.57%. The guard stopped the release with exit 75. At 23:54:28 the private 4202 scope showed 3,177 memory.high events and 74.67% full 10-second pressure after crossing 450 MiB. The separate 4197 scope showed 377 high events and 0.00% full at that instant. No OOM in either. Host full reached 33.54% with 47 GiB available in the preceding sample. Both scopes stopped. By 23:55:26 host full was 0.12%.

Run 4203, the 24 original inventory and export checks in a separate group, had reached at least 1,158,336,512 bytes at observation. It exposed the unlisted comparison writer. After classifying those destinations and releasing per-module syntax trees, 4211 ran 27 checks at a sampled cgroup peak of 223,813,632 bytes. This is at least 80.6% lower on the expanded selection. Different CPU quotas preclude a wall-clock comparison.

Equivalence used the same source under 60% of a core. The old walker in exp4205 read 718 modules twice in bounded chunks to avoid another memory spike. The streaming version exp4210 collected the cross-file references as it went. SHA-256 prefixes agree for the 72 routers (95933742adcc), 1,489 normal sites (83cc24e7862a), 1,489 strict sites (fcd143748ac5) and 47 destination lists (52a653f154d9). The checks include module, function, line and both flags in order. This bounded reference took 20.142 CPU seconds versus 11.823 seconds, peak RSS 193,456 versus 177,168 KiB. The reference is deliberately different from the old in-memory implementation. The two comparisons answer different questions.

The original SpawnBudget scenario used its existing command shim and fake provider. A private unittest subclass logged the count at the original assertion without changing its budget or verdict. In 4229, 4231 and 4236 the same one-reading planning scenario took 199, 189 and 183 Git processes. The first fix avoids a redundant review precheck. The second shares one snapshot for path and text projections. The net reduction was 16/199 (8.0%). Add and write-tree calls each dropped by five. The historical task baseline was 274 and a separate earlier trace already reached 188. These trials do not establish an end-to-end latency improvement.

The read-only T-12187 trial at 00:20 UTC ran train.selection_summary on 28 days of the Sampo ledger. Of 468 trains, 35 landed nothing and 433 lacked the execution selection. Zero trains qualified. The rate of failures outside the selection and gate wall quantiles are unknown. Future counts use the union of named selections including confirmations, compared with settled verification for each exact merge SHA. A selected name says nothing about the test being run on the final tip. This report cannot authorize skipping a test.

The private cache trial 4249 sampled every eighth name sorted from the 5,751-class manifest. It retained the 719 classes' real input lists, 2,264 cache rows and 2,875,017 path references. It used constant synthetic file values and two extreme reuse scenarios. Both implementations produced the same digest of winning records and join keys in both orders. With all rows current the two CPU readings went from 0.3612 and 0.3910 seconds to 0.1140 and 0.1146, a 69.6% mean reduction. When every row missed and there were join keys to calculate, 0.5599 and 0.7345 became 0.4805 and 0.5207, a 22.7% reduction. This measures lookup only. The uncached release does not use these savings.

Trial 4253 alternated the prior and current test_live_page.serve functions three times each on isolated loopback, waiting 15 ms then timing stop, shutdown and close. Medians were 487.10 and 35.07 ms. The 452 ms saving per idle server excludes browser and page time. The 17 checks in 4252 included one real headless browser case. No class-wide runtime target is inferred.

## December 18 UTC · Cost of selection and exploration

In a private copy of Sampo’s indexed run cache, exp4157 held 241,534 path keys, 5,751 classes and 22,065,557 dependency references. To isolate selection, load once, simulate whole-file edits without function ranges, then run old/new and new/old in the same process under 35% of one CPU. Compare a sorted digest over files, counts, selected classes, recorded classes and untouched evidence. No gate credit.

| File | Mean CPU seconds before | After | Selected files / classes in both |
|---|---:|---:|---:|
| core.py | 2.149 | 1.370 | 1,324 / 5,653 |
| bench_swe.py | 1.765 | 1.205 | 587 / 2,125 |

The selection phase used 36.3% and 31.7% less CPU respectively. Peak process RSS increased from 160,216 to 165,636 KiB over the combined run. Both digests matched in both orders. Cache loading took another 1.134 CPU seconds. Excludes discovery, verification and the model.

T-6052 ran scripts/sampo_exploration.py --days 14 over Sampo builder runs ending December 4 at 23:05:46 through December 18 at 23:05:46 UTC. Private receipt exploration4135 found 159 builder runs with 92 unmatched, 67 bound to a unique assignment, 58 measured lanes with visible edits and three with no observed edit. Runs and lanes are different units. For the measured lanes, 41,411,472 of 317,362,814 logged tokens came before the first observed edit. Median pre-edit share was 12.36%. Replies using visible exploration tools before the first edit accounted for 22,349,948 tokens, including 19,129,239 cache reads, 2,724,198 cache writes, 1,274 fresh input and 495,237 output. Median exploration was 265,300 tokens per measured lane and median share was 6.97%. The instrument recognizes explicit tool calls and simple shell commands. An unrecognized edit could move that boundary. Neither this share nor cached token volume establishes waste or dollar savings.

## December 18 UTC · Release 4046

Run 2ff6540b7e251591 at 542f0709f4 began full testing after preflight and ended red at 23:06:42 UTC. The native receipt in the Sampo run cache ending in -1038324-w8a207fe9.json records 37,620 tests, 8 failed classes of 5,768, 0 unrun, 0 cached, 0 joined, 3,652.6 seconds of wall time and 16,279.49 CPU seconds. This was a partial verdict and produced zero new verified deliveries. Across 1,937 guard samples, minimum available RAM was 45,411 MiB, maximum scope memory 4,787 MiB and maximum ten-second full memory pressure 0.36%. The verifier completed without a resource stop.

Including preflight, 65 minutes 10 seconds per attempt requires at least 23 unique verified tasks per successful batch for 500/day even with continuous utilization. At 80% utilization and 80% yield the minimum rises to 36 submitted per batch, before additional diagnostics or rework. Measure actual eligible batch size and failure rate before scaling. This attempt provides no live agent step latency, model tokens, retry or stall sample. Keep the earlier live windows separate.

## December 18 UTC · 21:58 comparison

The two windows end on December 17 and 18 at 21:58 UTC. The same Sampo-only flow report used `--steps --trees --contracts --inbox --batches` and explicit 24-hour start and end timestamps. Private receipts are flow4045-16.json and flow4045-17.json. This is a rolling comparison under changing scheduler availability. In the second window builders were held. It cannot estimate an improvement in autonomous throughput.

| Measure | Earlier 24 h | Later 24 h |
|---|---:|---:|
| Verified deliveries / closes | 39 / 48 | 3 / 9 |
| Strong / weak / refused / pending linked | 42 / 4 / 2 / 3 | 7 / 2 / 0 / 4 |
| Unique starts / launches / verified from starts | 18 / 24 / 0 | 0 / 0 / 0 |
| Recorded step p50 / p95, ms | 71 / 53,355 | 29 / 1,741 |
| Step errors | 47 / 2,291 (2.05%) | 2 / 4,250 (0.047%) |
| Repeat launches / launches | 6 / 24 (25%) | 0 / 0 (undefined) |
| Observed stalled tasks | 0 | 0 |
| Logged tokens / close | 4,696,151 | 20,540 |
| Logged tokens / verified | 5,779,878 | 61,619 |
| Total tokens / rows / missing usage | 225,415,239 / 416 / 15 | 184,857 / 34 / 0 |
| Reported dollars / unpriced rows | 27.84 / 7 | 0.0832 / 0 |

Linked pending overlaps strong closes. The 22:01 inventory has 3,703 tasks, 450 refs, 936 checkouts, one merge record and 25 linked obligations. Its 866 inbox tasks are a subset. All 169 unmerged task refs have now been inspected. None is counted as merged based solely on that inspection.

## December 18 UTC · Protected run 4003 and synthetic scheduling checks

The protected release on 6b9c8b6268 reached the full suite. Across 463 samples the minimum available was 46,766 MiB, peak scope memory 3,378 MiB, peak temporary storage 859 MiB and maximum ten-second full memory pressure 0%. The scope exited after an independently reproduced doctor failure. No new release or completion credit.

In a one-slot pool replay an urgent planner refusal went from zero retained-lane starts to one. The first candidate attempted the same refused offer three times, the corrected version once. No planner actually ran. A 300-task comparison and the error controls are in [diagnosis](DIAGNOSIS.md). No new autonomous window has run since the freeze.

## December 18 UTC · Release 3984 and isolated comparisons

Preflight 3984 stopped on three cross-file mismatches at e9ebb13ff7. Its 95 samples showed at least 48,286 MiB available, 2,359 MiB peak scope memory and 0% peak full memory pressure over ten seconds. No completion credit.

With independent python3 -B processes on e9ebb13ff7 and bdb639b106, load a 100,000-row CSV through dataproof._open under the same 60% single-core and 1.5 GiB hard limit. Columns are i, kind, body and last. For i from 0 through 99,999 use i, line-{i%30}, user text number {i} and end{i}. Count, sum(i) and maximum body length matched at 100,000, 4,999,950,000 and 22. Process peak RSS was 66,292 → 26,376 KiB (−60.2%). CPU seconds were 0.111 → 0.100 on one pair. SQLite still holds one in-memory table.

The isolated 3995 failures reproduced one writer request on a retry with no lesson, an admitted checkout on HEAD timeout and a rejected report that omitted the missing field. The corrected fixtures saw zero writer calls, kept the task open on missing lesson, held the unreadable checkout and named CHANGELOG. The branch and checkout probe count before status fell 3 → 2 on an unlanded branch and 4 → 3 on equal tips. The last matched full-day windows below measure actual throughput.

## December 18 UTC · Memory and census controls at 21:17

Two isolated Python processes per implementation read the identical plugin tree from 9e63f0379c with wired._scan(plugin, census=...), PYTHONHASHSEED=1 and inference and background jobs disabled. Separate the full graph and the narrower default-path check. Each cell below represents one process, without a cache. Measure with time.process_time, time.monotonic and resource.getrusage(RUSAGE_SELF).ru_maxrss. Compare all rows, skipped files and sorted status pairs as JSON. The repeated parse trades CPU for lower memory. This does not measure scheduler throughput.

| Work | Peak KiB before → after | CPU seconds | Wall seconds | Exact comparison |
| --- | ---: | ---: | ---: | --- |
| Full usage census graph | 1,074,584 → 327,020 (−69.6%) | 6.92 → 7.90 | 7.06 → 7.99 | 1,328 rows, 6,192 statuses, no skips, SHA-256 prefix 4bf6861e6e49 |
| Close check graph | 1,069,700 → 373,888 (−65.0%) | 5.32 → 6.28 | 5.41 → 6.37 | 6,192 statuses, no skips, SHA-256 prefix 5613446f5b7f |

The measured candidate contained both streaming patches. The final f819d8cac1 additionally preserves mapping order. Evidence is in private wiring3917/graph3967 through graph3970. The original low-limit integration fixture was stopped during memory throttling, then the new code passed 130 tests under the same 900 MiB soft and 1,536 MiB hard limits in 139.1 s. At the 112 s sample the group peak was 625,823,744 bytes, with zero high, max or OOM events.

Release preflight 3950 sampled 115 times, 47,898 MiB minimum available, 2,709 MiB peak scope memory, 429 MiB maximum temporary volume use and 0% maximum full ten-second memory pressure. It failed the observer expectation before running the uncached suite. Do not count that as a delivery. The following delivery windows remain the latest matched measurement.

## December 18 UTC · Matched 24-hour windows ending at 20:54

Run `python3 -B scripts/sampo_flow.py --start START --end END --steps --trees --contracts --inbox --batches` with UTC boundaries on December 16, 17 and 18 at 20:54. The private flow3943 snapshots used the same report function on ba61827fc4. Verified means unique closes that satisfy the evidence and outstanding-check rules. The builder launch cohort is a separate denominator.

| Metric | Through Dec 17 | Through Dec 18 |
| --- | ---: | ---: |
| Verified tasks / closes | 11 / 45 | 6 / 12 |
| Unique starts / launches | 20 / 26 | 0 / 0 |
| Verified from that launch cohort | 0 | 0 |
| Logged steps | 2,994 | 4,111 |
| Step p50 / p95 ms | 62 / 49,928 | 28 / 1,896 |
| Errors / steps | 50 / 2,994 (1.67%) | 2 / 4,111 (0.049%) |
| Retries / launches | 7 / 26 (26.9%) | 0 / 0 (undefined) |
| Stalled tasks by ledger rule | 0 | 0 |
| Recorded tokens / close | 5,191,447 | 15,405 |
| Recorded tokens / verified task | 21,237,738 | 30,810 |
| Input / output | 7,426 / 4,200,792 | 68 / 30,218 |
| Cache reads / writes | 211,736,386 / 17,670,517 | 73,547 / 81,024 |
| Recorded tokens / total rows / missing token rows | 233,615,121 / 424 / 16 | 184,857 / 34 / 0 |
| Reported USD / unpriced rows | 28.79 / 8 | 0.0832 / 0 |

The first period excludes 28 pending checks, four weak closes and two later gate refusals. The second excludes four pending and two weak closes. Credits roll out of the 24-hour window as its boundary advances. No autonomous workers were launched during the latter window. Sampo's spend ledger does not include the supervising engineering session. Faster steps or lower token totals cannot establish a model improvement. The reboot interrupted a verifier, which is outside the ledger's stalled-task count.

The later snapshot has 3,677 open non-deferred briefs plus 26 deferred. There are 2,628 open units after batching. Of 866 visible inbox items, six have criteria. There are 169 unmerged task refs, including four exact returns. The others comprise 66 missing returns, 45 change requests, 10 stale returns, 26 outside the current index, 17 unbound and one mismatched acceptance.

## December 18 UTC · Current measurements at 19:19

Run `python3 -B scripts/sampo_flow.py --start START --end END --steps --trees --contracts --inbox --batches` on 99bb2d70ce. Boundaries are December 16, 17 and 18 at 19:19 UTC. The private outputs are flow3813.json and flow3814.json. Historical numbers below remain separate snapshots.

| Metric per 24 hours | Through Dec 17 | Through Dec 18 |
| --- | ---: | ---: |
| Verified unique tasks / unique closes | 11 / 36 | 15 / 18 |
| Unique launches / launch events | 23 / 30 | 0 / 0 |
| Launched and verified in window | 0 | 0 |
| Logged steps | 4,656 | 4,094 |
| Step p50 / p95 in ms | 52 / 37,797 | 28 / 1,916 |
| Errors / steps | 56 / 4,656 (1.20%) | 2 / 4,094 (0.05%) |
| Retries / launches | 9 / 30 (30%) | 0 / 0 (undefined) |
| Stalled tasks | 1 | 0 |
| Recorded tokens / rows | 308,474,291 / 505 | 184,857 / 34 |
| Tokens per close / per verified task | 8,568,730 / 28,043,117 | 10,270 / 12,324 |

The first window excluded 19 pending linked checks, four weak and two subsequently refused closes. The second excluded two weak and one pending close. Neither cohort produced a verified same-window launch. Recovery supervision is outside the recorded spend. Fewer launches change the work mix, so these ratios cannot estimate model efficiency, autonomous throughput or causality. This snapshot precedes later task transitions.

At the snapshot there were 3,706 open records including 26 deferred, 2,631 open work units after batching, 878 visible inbox items and 169 unmerged task references. These sets overlap. Of the 169, 66 lacked returns, 45 had requested changes and ten had stale returns. Pending release records reached zero. The inventory is per object and includes additional kinds of branches.

### Release 3750 and the controller trial

The release ran from 18:13:52 to 19:06:06. The cold suite 53f595541bc2f15b ran 18:16:48 to 18:59:36, 37,308 tests across 5,729 jobs, 2,568.1 seconds elapsed, 18,751.52 CPU seconds. Instrumentation counted 846,473 Git and 91,115 fm subprocesses. No joined or cached job supplied the pass. Expected failures and conditional skips limit reuse to 1,334 proven modules. The six checks covered doctor, roundtrip, 20 hook benchmark runs, the plugin UI, replay and workflowlint. All 45 records across 40 tasks were green. Nineteen linked obligations were still open because the tasks had not closed by the snapshot.

On 257 ten-second samples the median load was 10.39 and peak 19.33. Available memory was 14,008 MiB at median, 10,652 MiB at minimum. Median active class count was eight. No pressure stop fired. The separate shadow trial at e10f0df4f5 used two fresh single-task controllers for T-14275 and T-14302. Each ran 31 ticks between 18:25:07 and 18:55:07, with tick spacing 59.962 to 60.076 seconds. Six task records remained unchanged. No builders or inference ran. See the private gate3750 and small3762 receipts.

## December 18 UTC · 250-class failure accounting

The CheckCounts test checks the real nested runner's 250 distinct failures, 200 saved rows and 245 additional names in the printed summary. The failure triggers a real second check. A cold release on 9021e782ae reported this class at 132.8 s. Its first observation lasted 13 ten-second samples and a second execution occupied 11 samples, including the end of the run.

Trial 3695 alternated the existing fixture and the same fixture with warmpool.py next to its copied run.py and SAMPO_TEST_WARM=1 on that check alone. Both ran at low priority on logical CPUs 6 and 14 with one slot in a private home alongside the suite. Times in order were 136.456, 13.549, 15.214 and 121.685 seconds. Four of four ran without skipping, with identical assertions. Mean elapsed time fell from 129.071 to 14.382 s (88.9%). Two observations per arm do not establish a whole-pipeline effect. The calling process's CPU measurement excludes its separate server, so omit it. The command, logs and launch details are in the private counters-BGBMgQZi directory and [the decisions](../DECISIONS.md).

## December 18 UTC · 16:50 measurement on 9021e782ae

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

Reproduce with python3 -B scripts/sampo_flow.py --steps --trees --contracts --inbox --batches and adjacent --start and --end UTC boundaries at 16:50:00Z on December 16, 17 and 18. Private outputs flow3660.json and flow3661.json. Counted 384,943,321 and 187,442 tokens. Of 631 and 35 rows, 23 and zero lack token counts respectively. Reported spend was $40.9993 and $0.0920. The open inventory contains 1,639 captured, 1,599 planned, 237 active, 138 blocked and 68 verifying. A further 26 are deferred.

## December 18 UTC · Two widths at 9af83dff1e

Release 3537 began at 15:33:04 UTC. After the initial screen the full run began at 15:35:53. With that run active, trial3540 ran scripts/sampo_trial.py in separate networkless homes on four logical CPUs at low priority. Each batch starts empty. The worker is a script and the CLI, scheduler, Git and verification checks are real. Each task needs a failing and passing criterion, a committed green file, a verified launch and a clean exit. No model or paid call was made.

| Order | Width | Tasks | Peak | Runner seconds | Wall seconds |
|---|---:|---:|---:|---:|---:|
| Initial check | 2 | 2 | 2 | 11.693 | 13.922 |
| 1 | 1 | 10 | 1 | 31.855 | 37.653 |
| 2 | 2 | 10 | 2 | 47.570 | 53.929 |
| 3 | 2 | 10 | 2 | 55.393 | 64.182 |
| 4 | 1 | 10 | 1 | 47.985 | 58.321 |

All 42 passed. No retries, unmatched launches, stalls or blocks. The matched 20 at each width took 95.974 versus 118.111 seconds. Runner time alone was 79.840 versus 102.963 seconds. Width two took 23.1% longer end to end and 29.0% longer inside the runner. The single worker edits directly while the pair creates and integrates lanes. Load varied. Two pairs do not isolate the cost of each operation. In three separate interruptions after claim, marking or publication, recovery retained both compatible tips, excluded the conflicting third lane and published exactly once across repeats.

The Sampo ledger has 19 land_train events from Dec 16 00:00 UTC to Dec 18 15:51 UTC, ending at Dec 17 05:35:48 UTC. Sum seconds and gate_s per event and count distinct lanes in data.lanes. The 19 took 20,083.2 train-seconds and reported 13 distinct landings, or 2.33 per train-hour. Nine empty trains consumed 4,784.3 seconds (23.8%) and recorded zero gate seconds under the old accounting. The ten other trains reported 12,473.3 gate seconds. These are overlapping intervals in some cases. Neither rate represents verified deliveries per day.

## December 18 UTC · Release 3446 on 8ab23d0a8f

The early screen passed. Cold run 2144e1b5e509129c ran all 37,116 tests in 5,717 classes with zero cached, joined or missing classes. It failed 57 classes in 2,622.7 seconds using 19,759.61 CPU seconds. It started Git 840,473 times and the CLI 90,605 times. The complete attempt from 14:40:24 through 15:27:19 took 2,815 seconds. All six remaining checks and 45 pending records are still due. No closure or restart was authorized by the failure.

The 263 ten-second samples showed median and peak one-minute loads of 13.43 and 23.19. Available memory reached a minimum of 8,893 MiB and median of 14,995 MiB. Three samples fell below 10 GiB. Eight test processes were active at the median. At this duration 500 deliveries per day would require 16.29 verified tasks per cycle even before diagnostics. A successful cycle with 16 deliveries each would be insufficient.

## December 18 UTC · 15:04 measurement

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

Read-only reproduction on 8ab23d0a8f used `python3 -B scripts/sampo_flow.py --start 2026-12-16T15:04:00Z --end 2026-12-17T15:04:00Z --steps --trees --contracts --inbox --batches` and the same command shifted one day forward. See local flow3483.json and flow3484.json. Two verified results crossed the reporting boundary since the prior sample. Use the table for the adjacent windows.

### T-14322 · Units and attribution

Change 0da70d51c3 exposes the itemized share and uses the same multipliers as cost.weighted. The two fixed windows reproduce the existing total traffic, cache reads, price, unpriced and missing counts. No dollars are estimated from these weights.

| Sampo-tagged spend | Dec 17 | Dec 18 |
|---|---:|---:|
| Itemized / rows | 608 / 631 | 35 / 35 |
| Fresh input | 11,742 | 70 |
| Output | 6,932,807 | 30,391 |
| Cache reads | 350,601,479 | 74,205 |
| Cache writes, including one-hour | 27,397,293 | 82,776 |
| One-hour subset | 25,682,934 | 82,776 |
| Weighted itemized input equivalent | 123,244,741.65 | 324,997.50 |
| Reported USD / unpriced rows | 40.9993 / 13 | 0.0920 / 0 |

The much wider Claude transcript sample below is a separate measurement. It includes main sessions, builders and subagents across Sampo checkout paths. Do not add those numbers to spend.jsonl. Read only cost.project_folders for Sampo, filter cost._entries for assistant usage with positive weight, deduplicate by message ID as cost.scan does and aggregate with cost.weighted. Input size is fresh input plus cache writes and reads. Local measure3465.json holds aggregates. The two seven-day windows overlap.

| Seven days ending UTC | Dec 14 14:57:53 | Dec 18 14:54:00 |
|---|---:|---:|
| Messages with usage | 161,052 | 96,077 |
| Weighted input equivalent | 3,917,582,170 | 2,661,149,519 |
| Cache read share after weighting | 54.89% | 58.48% |
| Input p50 / p95 | 101,089 / 425,259 | 121,706 / 502,644 |
| Main p50 / p95 | 266,432 / 682,861 | 312,181 / 688,280 |
| Lane p50 / p95 | 88,378 / 181,804 | 85,179 / 176,012 |
| Subagent p50 / p95 | 100,208 / 372,057 | 135,320 / 423,650 |
| Messages at 200k or above | 28,975 | 26,342 |
| Their weighted share | 32.92% | 43.74% |

The original alert logged 3,535,557,394 weighted tokens and 454 closes. Reaching 6M with that denominator would have required 811,557,394 fewer weighted tokens (22.95%). The current transcript reconstruction does not match that historical numerator. The alert used a cached rolling scorecard and different source coverage. Attribution of the difference is unknown. Neither a 200k threshold nor a cache hit tells us which text was necessary.

### T-14249 · Review rounds

Use sampo_flow.review_rounds over the same UTC periods with core.ledger_events kinds review_cost, pilot_review and pilot_escalate. Mean cache writes / reads per review from review3485.json are shown for one and five lenses. All review tiers were inferred from a unique medium pilot class. One review can contain several calls.

| Seven days ending | Runs / tasks | One lens | Five lenses | Escalations |
|---|---:|---|---|---:|
| Dec 14 | 1,190 / 267 | 334 runs, 49,702 / 321,418 | 345 runs, 308,007 / 2,229,872 | 64 |
| Dec 18 | 255 / 78 | 74 runs, 33,695 / 197,621 | 53 runs, 303,883 / 1,983,244 | 53 |

Zero runs in either window recorded per-call stop reasons. Counts of truncations and retry calls are unknown. Aggregate output above 8,000 tokens can span several turns. Different difficulty and lens selection prevent attributing the cache difference to parallelism alone.

## December 18 UTC · Release 3375

Release 3375 on 6058746e12 ran from 13:43:27 to 14:29:16 UTC. The early screen passed. Full run ffa469a48feb4162 ran 37,045 tests in 5,709 classes with zero cached, joined or missing classes. Two failed, test_hunks.Hunks and test_lane_train.FastForwardMoment. The four prior failures were absent. The suite took 2,574.7 s and 19,362.85 CPU seconds, with 841,978 Git starts and 90,496 CLI starts. The six later diagnostics did not run. All 45 records remain unsettled and 19 linked obligations still need inspection. No live task credit came from this attempt.

In 258 ten-second samples median and peak load were 13.21 and 18.54. Minimum available memory was 11,937 MiB, median 15,606.5 MiB, and median observed concurrency eight test classes. There were zero samples over load 24 or below 10 GiB available. The cold suite alone would require 14.9 real verified deliveries per cycle to sustain 500 per day. Including the preflight took 2,749 s and requires at least 16 on average before adding any other serial overhead. A count of checks for past merges is not a count of delivered tasks.

## December 18 UTC · 14:24 measurement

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

Run `python3 -B scripts/sampo_flow.py --start 2026-12-16T14:24:00Z --end 2026-12-17T14:24:00Z --steps --trees --contracts --inbox --batches` and advance both dates by one day. Private snapshots 3430 and 3431. Reported usage was 384,943,321 and 187,442 tokens including 350,601,479 and 74,205 cache reads. 23 of 631 and zero of 35 records lacked token counts. Charges were $40.9993 and $0.092 with 13 and zero unpriced rows. The earlier window had 28 distinct starts, the later one zero. Only 11,910 tokens in the later sample were assigned to tasks.

For card attribution run `python3 scripts/sampo_card_day.py --state state --day 2026-12-17 --end-byte 356895907` from the Sampo root after integration. In the repair checkout point --state at the primary state directory. Check the suffix hash 835fa9743b84751a4abf582076c3d67bdae30762455026b8c3e70857527b0a09. It covers rows before and after the day. One row was skipped in the bounded slice. There were 8,647 valid rows that day, 18 starts and 18 returns. Sixteen matched builder windows included 67 routed reads and eight library notes. Zero attributable outline results means the pass rate and savings are unknown. This was an observation, with no replay or model calls.

## December 18 UTC · 13:39 measurement on f8d625f45d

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

Run `python3 -B scripts/sampo_flow.py --start 2026-12-16T13:39:00Z --end 2026-12-17T13:39:00Z --steps --trees --contracts --inbox --batches` and advance both dates by one day. Private snapshots 3372 and 3373 report 384,943,321 and 187,442 tokens including 350,601,479 and 74,205 reads. Usage was missing on 23 of 631 and zero of 35 rows. Reported costs were $40.9993 and $0.092 with 13 and zero unpriced rows. The earlier window had 28 distinct starts. Neither cohort delivered a verified close within its window.

The release sampler recorded 252 ten-second observations, median eight visible class labels, one-minute load median 13.05 and p95 18.52, peak 21.98, available memory minimum 11,348 MiB and median 16,077 MiB. The release counted 841,241 Git, 9,174 Python, 90,459 fm, 15,954 hook, 1,588 bwrap and 28,837 other spawns. Model speed and VRAM were unmeasured here.

## December 18 UTC · 12:48 measurement on d56a3662ce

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

Run `python3 -B scripts/sampo_flow.py --start START --end END --steps --trees --contracts --inbox --batches` for each day at 12:48:00Z from December 16 through December 18. Outputs 3303 and 3304 in the private recovery workspace. Token totals were 384,943,321 and 187,442 including 350,601,479 and 74,205 cache reads. Of 631 and 35 usage records, 23 and zero had missing counts. Only 11,910 tokens in the latter period had task assignments. The totals omit the supervising sessions' unreported work. Reported charges of $41.00 and $0.092 exclude unknowns. Thirteen earlier records were unpriced.

Run 3244 on the unchanged build failed four of 5,700 classes, with 36,903 tests, no cache or join and no missing classes. Wall time 2,476.4 s, CPU 18,555.57 s. Counts include 844,025 Git starts and 90,114 CLI starts. In 248 ten-second samples median one-minute load was 12.32, peak 22.08 and minimum available memory 12,519 MiB. At this wall time the suite alone needs 14.33 verified deliveries per batch to meet 500 per day. At a 50-minute total cycle it needs at least 18 per batch on average. A 45-record batch with just 12 audit-only candidates cannot reach this rate by reusing the suite alone.

## December 18 UTC · Cold map and context checks through 12:39

Three independent read-only builds of the complete map against d56a3662ce, with isolated caches, the same hash seed and no network, preserved all output field hashes. The fixture had 1,100 test links, 956 pairs, 17 failure entries and eight hot entries. The local evidence directory was a scratch folder in the sampo-flow checkout, not kept in this repository. These are cold builds during another test run. CPU is Python process time, excluding Git children.

| Variant | Wall seconds | Median seconds | Median Python CPU seconds |
|---|---|---:|---:|
| d56a3662ce | 10.144, 10.363, 10.719 | 10.363 | 4.700 |
| Ownership filter only | 11.582 | 11.582 | 4.781 |
| Filter plus shared history, 83fcf4144a | 6.550, 6.623, 6.436 | 6.550 | 3.895 |

Median wall time fell 36.8% and measured Python CPU fell 17.1%. Full Git walks fell from four to two, one per window. The filter reduced 21,110 commits to 42 matching subjects and 3,999 tasks to 18 candidates. The ledger still read 204,608 events. Eligible conversions fell from 138,333 to 237.

On 1,311 shipped reference cards, the number missing the first complete item fell from 14 to zero. Seven longer than 900 characters fell to zero, with mean length 832.7 to 831.9 and maximum 901 to 900. Four synthetic first-touch cases improved from one relevant suggestion to four. Two useful file offers previously displaced by stale entries were both shown after the repair. No task accuracy, generation cost or model parity estimate follows from card visibility.

## December 18 UTC · Closing a task on a cold checkout

At 12:10–12:15 UTC the release ran on d56a3662ce. The candidate for these dry runs was the tree in 5a31775953. Ran `sampo task finish ID --dry --json` with foreground test workers disabled, a read-only Sampo checkout and state, isolated HOME, no network and a separate writable temporary directory. The read-only mount prevents refreshing map.json. It models cold cache misses, not repeated warm lookups. Each row ran candidate, baseline, candidate in that order. Each command returned the same missing-audit report, exit code 1, with the same input digest. Seconds include process startup.

| Task | Baseline | Candidate first | Candidate second |
|---|---:|---:|---:|
| T-4881 | 15.21 | 3.45 | 3.55 |
| T-11758 | 17.27 | 5.34 | 3.67 |
| T-10056 | 4.14 | 5.66 | 5.50 |

An instrumented T-4881 baseline took 25.76 s under cProfile, 21.52 s in map.load including 9.41 s in map._broke. The profiling invocation differed from the ordinary CLI report, so only uninstrumented commands enter the table. T-10056 had four changed files and lay outside the three-file lookup. It became slower under concurrent load. The experiment cannot separate host contention from all other effects. No throughput, spend or model-quality estimate follows from the screen.

For T-6864 the read-only 11:57:55 audit classified 72 verified closes. First exposure was missing on 53 without an observed runner brief plus 12 runner launches without a brief. Five had legacy records and two arrived late. Usage was missing the session ID in 16 and a launch in 56. Wall time was missing in 46. These categories overlap. Zero had a complete comparison. Only prospective matching can close the gap.

## December 18 UTC · Release and startup measurements at 11:50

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

Run python3 scripts/sampo_flow.py with --steps --trees --contracts --inbox --batches, --start and --end at 11:37:00Z each day Dec 16 to 18. Private outputs 3213 and 3214. Usage had 384,943,321 and 187,442 tokens, including 350,601,479 and 74,205 cache reads. The first window was missing 23 token rows and had 13 unpriced rows. Both exclude external lead work.

On 01ab8ae368 the 10:46:28 UTC release passed 397 preliminary tests. Run ebdfe9de69497a54 at 10:48:55–11:32:16 took 2,601.1 s wall and 19,379.98 CPU seconds. All 5,672 classes ran with 36,693 tests, zero failed or omitted classes and zero cached or joined classes. Individual skips and expected failures still restrict module evidence. The native check accepted a complete probe with 1,328 verified modules. The run spawned 889,576 Git processes. At 260 samples taken 10 seconds apart the 1-minute load median and p95 were 14.48 and 19.50, maximum 27.83. Available memory stayed above 12,737 MiB. Median concurrency was eight test classes. Doctor and roundtrip passed, then SessionStart failed the third ordered check at 11:33:36. No full receipt.

| Private observation | Earlier | Later |
|---|---:|---:|
| Sparse checkout dry heal, 7 trials, median ms | 53.76 | 26.74 |
| Sparse heal lstat calls | 22,786 | 4,984 |
| Empty boot scan in 20 paired fresh processes, median / p95 ms | 36.36 / 43.61 | 7.89 / 9.39 |
| Cold hook recommendation in 17 pairs, empty, median ms | 14.54 | 10.48 |
| Same control with a Python match, median ms | 32.88 | 33.97 |
| Git diff-files on one fresh disposable checkout, ms | 530.56 | 7.96 |
| Full hook benchmark, SessionStart median / p95 ms | 70.0 / 168.2 | 76.9 / 147.0 |

The last row compares release 3157 to detached screen 3234 on 6311f8bfbd using python3 plugin/tests/bench_hooks.py --runs 20. The 20-sample p95 is the largest observation in this benchmark. In 3221 it was 213.7 ms. In the SessionStart-only 3229 probe the first sample took 282.4 ms and the other 19 took 66.2 to 74.1 ms. Stop and isolate Git. In fixture 3231 the 22,802 paths with timestamps in the index's second held 276,187,156 bytes. An ordinary git update-index --refresh after build reduced that count to zero. In 3230 only 6,926 paths were affected. The timing varies with checkout position within a second. Checks and comparisons used fresh disposable Sampo state. These measurements overlap and cannot be summed.

## December 18 UTC · Context selection on a fixed Sampo history

Same T-8000 class query on the repair branch with FOREMAN_WORKSET=embed. The source was the Sampo ledger and tasks at 01ab8ae368. Before each three-call sequence, read the recent finish list and the ordered lane_workset and finish records once. Count calls to core._read_brief. Block filesystem writes in the diagnostic and suppress index persistence. Use time.monotonic and process peak RSS in KiB. Each process was pinned to CPUs 0 and 8 at low priority. Other verification was running throughout.

| Per class_gate call | Original 0740e004e1 | 3dc6e3b911 | f24062f480 |
|---|---:|---:|---:|
| Brief reads | 14,688 | 165 | 165 |
| Elapsed ms, three calls | 434, 310, 308 | 123, 71, 68 | 78, 57, 57 |
| Peak process RSS in KiB | 205,648 | 103,456 | 101,484 |
| First successes among 47 plain lanes | 42 | 43 | 43 |

The new sample reads 98.88% fewer briefs. Median elapsed time fell 81.6%. One historical classification changed in this class. See [diagnosis](DIAGNOSIS.md) for the matching rule. The measure excludes provider calls, code generation and release time. The original measurement was taken on the staged park integration tree, which became 0740e004e1. The last measurement preceded removal of an unused test-only import.

## December 18 UTC · 10:39 rolling measurements and 10:35 release

| Sampo ledger metric over 24 hours | Ending Dec 17 10:39 | Ending Dec 18 10:39 |
|---|---:|---:|
| Verified deliveries / unique closes | 4 / 11 | 37 / 40 |
| Verified deliveries among new task starts | 0 / 28 | 0 / 0 |
| Timed tool steps | 5,910 | 4,017 |
| Step p50 / p95 in ms | 62 / 38,676 | 28 / 2,102 |
| Failed timed steps | 75 (1.27%) | 2 (0.05%) |
| Readmissions / launches | 16 / 37 (43.24%) | 0 / 0 (undefined) |
| Stalled tasks | 1 | 0 |
| Recorded tokens per close | 34,994,847 | 4,686 |
| Recorded tokens per verified delivery | 96,235,830 | 5,066 |
| Recorded cache reads / all tokens | 350,601,479 / 384,943,321 | 74,205 / 187,442 |
| Reported USD | 40.9993 | 0.092 |

Use `python3 -B scripts/sampo_flow.py --start 2026-12-17T10:39:00Z --end 2026-12-18T10:39:00Z --steps --trees --contracts --inbox --batches` and repeat one day earlier. Raw private summaries are flow3143.json and flow3144.json in the repair checkout's .fm-scratch. The later window measured supervised recovery with no launches. All 37 verified closes came from earlier work. Three weak closes are excluded. External assistant costs are unknown. Of 631 earlier usage rows, 23 lack tokens and 13 lack prices. All 35 later rows report both. Aggregate ratios do not measure a new model or the marginal cost of a task.

Suite ad4d1abf7fd704cc ran on 168a7ee1d4 from 09:52:08 through 10:35:45 UTC. All 5,668 classes ran, with 36,655 tests, seven failing classes, zero cached or joined, 2,617.3 s elapsed, 19,405.28 CPU s and 891,763 Git invocations. **Zero deliveries** from this run. The six additional checks were still due. In 261 ten-second samples between 09:52:21 and 10:35:42 the median active class count was eight. Minimum available memory was 12,278 MiB. One-minute load at p50 / p95 was 14.49 / 18.11 and CPU pressure 6.09% / 16.58%. No sample exceeded load 24 or fell below 10 GiB available. The repair checkout's private gate3074.path points to the run log and samples.

## December 18 UTC · 09:43 complete suite attempt

The fresh run on d2b7deb889, ID `5e1dd3509d10e879`, ran 36,541 tests in 5,663 classes between 09:00:19 and 09:43:03 UTC. It recorded 19,485.57 CPU seconds in 2,564.5 elapsed seconds, about 7.60 CPUs on average. The selection ran to the end with zero missing jobs. Coverage is partial because 18 failures across five classes make the result red. All six extra checks remain owed. The earlier 07c9690e4 run took about 52 minutes with seven slots and two red classes. This run allowed ten slots, normally eight in bulk. Different changes and loads preclude attributing the timing difference to concurrency alone.

Private `.fm-scratch/gate3007.path` on the repair checkout indexes the log, result and resource samples. Over 233 ten-second samples from 09:04:21 through 09:43:02 UTC the median active class count was eight, median / p95 one-minute load 13.75 / 19.04, minimum available memory 14,172 MiB, median / p95 CPU pressure 4.33% / 23.08%. Four samples exceeded load 24. Earlier Chromium activity fell outside this series. The release produced zero task credits.

## December 18 UTC · 09:36 hook CPU

32 alternating pairs per event after two warmups per side. Private empty project seeded by `bench_hooks._scratch_project`, no background or network, CPUs 0 and 8, nice 19. Compared 4eac9477e with the same plugin plus just the bus and core changes from 00d6638dd and 5986b7d20. All normalized outputs agreed. CPU is summed user and system time of child processes. p95 is observation 31 of 32. Private data under the repair checkout's `.fm-scratch/small3008.path` in `paired3055.json`.

| Event | Old CPU ms p50 / p95 | New CPU ms p50 / p95 | Median change in p50 |
|---|---:|---:|---:|
| UserPromptSubmit | 82.55 / 115.90 | 82.90 / 92.94 | +0.4% |
| PostToolUse | 40.28 / 48.19 | 39.66 / 45.65 | −1.5% |
| SessionEnd | 40.34 / 45.28 | 37.84 / 45.09 | −6.2% |

The concurrent whole-suite run varied in load. Treat small differences as uncertain. The profile and import tests establish which work was removed. The earlier prompt optimization is already in both sides.

For T-4306, `sampo bench hooks --hook Stop:concern-hold --runs 30 --json` on 6d2dea43b8 used 5,000 old concerns and 50,000 ledger rows. Quiet held 0/30 and read 32 KiB per decision. Fresh held 30/30 at 40 KiB. Fresh followed by 400 old rows held 30/30 at 48 KiB. p95 was 1.199, 2.071 and 0.820 ms respectively, excluding startup and logging. These are synthetic decision costs.

## December 18 UTC · 09:09 focused resource check

Under the same private home setup, one test worker pinned to CPUs 2 and 10 at nice 19, uncached `python3 plugin/tests/run.py -j 1 --deadline 420 test_factory_web.ServedShot` ran once per tree. The browser and HTTP server used synthetic data. The CPU measure is the runner's process accounting.

| Served overview | Elapsed | CPU | Result |
|---|---:|---:|---|
| 6eb0c71cf | 52.4 s | 93.6 s | Passed, file size only |
| 724a31ea0 | 7.2 s | 8.5 s | Passed, checked session after reload, machine names and decoded pixels |
| Difference | −45.2 s (86.3%) | −85.1 s (90.9%) | One paired observation |

Private results are indexed by `.fm-scratch/green3012.path` through `green3014.path` under the independent repair checkout. The whole web test module then passed 37 tests in 32.9 seconds, 15.0 CPU seconds. Other load varied. Do not multiply these savings by task count or infer release speedup. No production inference ran.

## December 18 UTC · CPU time per hook

Two copies of the 878f1a223d plugin ran the same bench_hooks._scratch_project fixtures in a private network namespace on this 16-thread host. The second had only the 5f7ea60d5 patch. Each event used two warmups, then 32 pairs in alternating order on CPUs 0 and 8 under load. I measured user and system CPU of completed children with resource.getrusage. The comparison replaced temporary path prefixes in stdout. All 102 pairs including warmups matched. The p95 is the 31st ordered reading of 32. A separate hot import test exercises each of the first two calls.

| Event | Median CPU ms before / after | p95 CPU ms before / after | Median paired saving ms |
|---|---:|---:|---:|
| UserPromptSubmit | 88.22 / 79.98 | 103.67 / 90.52 | 9.95 |
| PostToolUse | 44.61 / 42.14 | 54.11 / 55.55 | −0.09 |
| SessionEnd | 41.88 / 42.38 | 45.18 / 46.20 | −0.75 |

The first row gives a 9.3% reduction in median CPU per prompt. The two controls show no consistent saving. These times describe small local fixtures. Project size, contention and different hook inputs affect real sessions. Raw timing vectors are in paired3000.json at the location recorded in the private small2992.path.

The verify run at 07:44:26 used 18,229.64 CPU seconds in 3,130.6 wall seconds with 887,049 Git and 88,938 fm starts. The green run at 04:03:05 used 17,850.64 CPU seconds in 2,971.2 seconds with 953,105 Git and 91,048 fm starts. Both averaged around six local cores. The older green at 23:45:47 on December 17 had 508,545 Git and 51,548 fm starts. Its routing records differ. The receipts alone cannot establish how much work ran elsewhere. Do not use the shorter time as a local capacity measurement.

## December 18 UTC · Verification cost on a fixed Sampo checkout

The isolated project used the 07c9690e4 checkout and exact T-8000 task bytes. No model, live task or project integration was involved. I sampled the process on its CPU clock at 12 ms intervals. The only candidate loaded into the comparison was plugin/lib/sampo/wired.py. A separate full scan used the same control and candidate checkout, hashing the sorted JSON output including all skipped paths. Results are single pairs under load, so they measure this operation only.

| Operation | Wall seconds before / after | CPU seconds before / after | Evidence |
|---|---:|---:|---|
| T-8000 task finish dry run with the same original checks and review | 29.95 / 8.66 | 27.73 / 5.78 | Both exited 0 with an empty gap list. Private small2963 profiles 2966 and 2970. |
| Full wiring scan including the scope traversal change | 26.965 / 19.997 | 26.377 / 19.266 | 6,132 statuses, 1,448 findings and zero skipped paths in both. Private small2963 scans 2971 and 2972. |

The dry run saved 71.1% of wall time and 79.2% of CPU time. Full scan wall time fell 25.8%. Peak process RSS for those full scans was 1,062,288 and 1,062,316 KiB. The scans had the same SHA-256, `6bca384ae19fb855071fbb1e270be44401785f296d420712dea8ddd97b5b51ec`. The five wiring modules passed 93 checks before the traversal change and 94 afterwards. The changed selection and concurrent load make those suite times unsuitable for a speed claim.

To reproduce the algorithm checks use `python3 plugin/tests/run.py test_wired_gate.NarrowProof test_wired.WiredVerb`. To compare public rows and status, call wired._scan on the same plugin directory in fresh processes and compare the rows, skipped list and sorted status triples. The task-specific reading needs its original unmodified brief and cannot be inferred from a later close.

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

At 07:52 the local integration moved to 444f8c88b. Two explicit waits now point to the four original prerequisites, removing the T-14235 closure cycle. The ten [unsupported inbox alerts](INBOX_REVIEW.md) were recorded as mistakes. No lessons were removed and no completion was credited. The new inventory holds 3,680 open tasks plus 26 deferred, 491 unmerged refs, 936 checkouts, 45 merge records and 19 linked deferrals. The 881 inbox entries are part of the open count. The scheduling graph has 2,631 open units including 227 batches and zero cycles. The raw unbatched graph separately flags 42 rows.

## December 18 UTC · Lesson attribution and dependency checks

* The 1,000 most recent Sampo failure records at review included 258 generic zero-duration timeout messages without a file across 165 tasks. With the same 1,498 lessons, the previous scorer reported 52 effective, four recurrent and 1,442 unscored. The corrected scorer reported five effective, zero recurrent and 1,493 unscored. This measures how many lessons could be attributed. It gives no estimate of model improvement.
* A private benchmark of 2,000 completed briefs and 1,000 failures with equal result rows reduced median CPU time from 111.74 to 6.98 ms in five alternating runs. With the live read-only snapshot, one CPU sample each was 1.62 and 1.40 seconds. Keep the synthetic and observed timings separate.
* At 07:30 UTC, adding either original T-13455 wait produced a witness through T-14235. Replacing both waits in memory with T-13451, T-13454, T-13460 and T-13477 left zero cycles and no missing nodes. The original and replacement check together used 53 to 56 ms of CPU per waiter on the loaded brief map. No status, check or approval had to change.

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

## December 18 UTC · Rechecking concern status

At 07:03–07:05 UTC, with the scheduler stopped and the verifier active, I compared one read per version over the same Sampo task and concern data. The probes used nice 19, CPUs 0 and 8, optional Git locks off and a no-op for core.write_atomic. They loaded the briefs before timing concerns.fold. Process CPU includes finished children. Both runs returned 898 rows with 76 landed. Sorted JSON SHA-256 was 67badc6b28e165b080fda8f11dd9bfd5749c0624436dffdcfe85b1ec194ee9b9.

| Measurement | 81721e011a | cedb5c85d7 |
|---|---:|---:|
| Briefs handed to _unlanded | 11,076 | 99 |
| Briefs with lane or branch | 1,053 | 1 |
| _unlanded wall seconds | 6.885 | 0.334 |
| Complete fold wall seconds | 8.226 | 2.394 |
| Complete fold CPU seconds | 10.116 | 2.109 |

Elapsed time fell 70.9% and CPU time fell 79.2% for this comparison. Only two completed lane-backed tasks had any concern link. One had an unfinished sibling. The comparison cannot estimate a percentile or autonomous throughput. The old and new caches had different histories. The new query had no prior finished-concerns.json to reuse.

## December 18 UTC · Early gate and queue snapshot

At 06:37:43 UTC on 7388649fc6, the private inventory contained 5,207 records. The 3,716 task rows include 26 deferred. Visible inbox items account for 891 of 1,648 captures. There were 1,987 rows with no acceptance criterion and 2,016 with no runnable check across the 3,716. The 42 tasks caught behind raw dependency cycles are distinct from the effective wait analysis that follows folded IDs. The 491 refs outside trunk included 201 local task branches. There were 936 worktrees, 45 pending post-merge records and 19 linked deferrals. These counts overlap.

On 71dead6c27 a fresh diagnostic checkout reported a SessionStart p95 of 512.5 ms. The next 20-run bench on that same tree reported 72.9 ms p50 and 133.8 ms p95. A separate instrumented cold invocation on the integrated pause source took 388.2 ms. The new build on 696af377ed ran before each separate command, adding about three seconds per command. Doctor skipped timing under pressure and the 20-run bench measured 77.2 ms p50 and 191.1 ms p95 wall time. It passed on the existing busy-host CPU rule. The four fresh first-event probes and limitations are in [REPORT.md](../REPORT.md). A hook is only part of a step. The earlier verified-day and per-task measurements remain the comparison until a new full window is observed.

## December 18 UTC · Matched guard replay and start cost

The final 20-run SessionStart check on ab31b6cbf4 measured 69.1 ms median and 144.9 ms p95. A second 60-pair run saved 3.91 ms wall and 4.03 ms CPU at the median. All 61 comparisons including the cold start agreed after normalizing only fixture paths. A newly created Git index can still make a cold start slow.

A Sampo-only snapshot at 05:39:03 UTC retained 5,000 distinct Bash command and working-directory pairs from the preceding 14 days. The filter required the main root or a registered Sampo checkout root. It omitted 226 rows with other locations on the way to the cap. The snapshot SHA-256 is c3bb4707fd7611fa03278b249e56f9135ca9615f1f55df3912461605ccb0795c. Commands stayed private and were classified without execution. In a network-isolated read-only checkout of 6839f9ee3a, run ./plugin/bin/fm replay with the private corpus and the unchanged October 9 baseline (SHA-256 d00e8415845b1a4ba9456ac5cd480f2d5f054dc8b3755d1ae781333647a32c62). Repeat with only plugin/lib/fmguard.py from d21f745ddd. Both commands returned zero and both summaries passed lanes._pm_diagnostic_complete. The two measured times were 765.6 and 242.1 seconds. Both had 131 labelled examples with zero drift, one matching historical command and 4,999 new calls. No full historical comparison is possible from that baseline.

The first cold SessionStart samples were above budget. An isolated doctor measured 196.5 ms p95. A 20-run bench_hooks.py on b4427d1b0a measured 93.2 ms median and 151.7 ms p95 against 150 ms. For the separate timer-import change ab31b6cbf4 the controlled comparison used two clean disposable checkouts and the real SessionStart fixture. Two rounds of 20 before and after gave p50/p95 of 72.8/138.5 vs 70.6/138.8 and 76.1/139.4 vs 68.0/133.4 ms. Across 60 alternating warm pairs the median difference was 4.01 ms wall and 3.95 ms CPU. Tail improvement was inconsistent. Retain the original budget.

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

## December 18 UTC · Measured delivery through 04:59:42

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

Claude's harness reported 211,850 tokens for four first attempts that stopped before editing, 530,874 for the subsequent builds and corrections and 394,603 for their reviews. That totals **1,137,327 reported tokens** for four integrated code changes, about 284,332 per change. These counts include repeated context and exclude the lead, triage, design and my own work. Cache splits and monetary cost are unknown. They are a separate measurement from Sampo's usage events. Do not add them to the ratios above or count integrations as verified deliveries. The initial four holds consumed 18.6% of the measured pilot tokens. It bounds the potential saving on these same four attempts.

The standalone sandbox suite timed out after 131.183 seconds overall. A sandboxed `task evidence --run true` had spent the 120-second command deadline trying to open idle, read-only CPU slot files for writing. In plugin/tests/run.py, _take now retries only EROFS on Linux with a read-only descriptor on the same existing file. It still requires a regular file, matching device and inode and the same exclusive lock. It never creates an alternate pool. Tests cover a busy slot from either side, unchanged bytes, symlinks, absent slots and a denied open. Repeating the 94-test module finished in 12.431 seconds with one optional Docker check skipped. The earlier run failed, so this comparison measures removal of a timeout. With no pre-existing pool the isolated fixture failed separately. The worker test now uses the private runtime mount that the real sandbox creates. All 16 focused checks passed. The production rule for an unavailable slot remains unchanged.

The uncached native run on f9b1c1820b passed 36,138 Python tests in 5,626 classes and the separate UI command. It took 51 minutes 39 seconds. Receipt df14d78d8c6d9742 has zero cached, joined, unrun, failed or admission-stopped checks. Only T-14673 qualified for linked proof. Its obligation cleared, taking the total from 18 to 17. No pending merge record was credited.

### Full-suite cost and failure analysis

The first attempt on 74b4ce8592 took 5,209 seconds. My launcher incorrectly passed PYTHONDONTWRITEBYTECODE=1 to all children. Repeating just the three cache-sensitive groups reproduced the failures in 2.3 seconds. I removed the exported setting and added a preflight for child interpreters. Both fresh tests and private application caches remain enabled. The same 23 checks across all seven affected groups passed on the original and combined code in 66.5 and 62.5 seconds. See [the diagnosis](DIAGNOSIS.md). The full successful run took 3,099 seconds, 40.5% less wall time than the failed attempt. The code, load and environment differed. This comparison cannot isolate one cause.

Between 03:11:44 and 04:03:23 UTC the verifier used seven slots. In 207 samples available RAM stayed at or above 15.87 GiB. Peak ten-second full memory pressure was 2.33%. The previous successful 9eefbcbfb6 run took 1,860 seconds. At the latest duration one serialized verifier could run at most 27.9 such gates per day. Reaching 500 would require at least 18 independently verified results per successful gate on average, even at perfect utilization. That is a necessary capacity bound. It excludes reviews, failures, restarts and lack of ready work.

The first native verifier starting 00:45:30 UTC ran with seven test slots and inherited the wrong cache environment. Across 347 host samples recorded at approximately 15-second intervals, available memory reached a low of 15.84 GiB. The largest ten-second full-memory pressure was 2.32% and peak one-minute load was 16.88. GPU memory peaked at 6,375 MiB across all processes. These are host observations and include unrelated work. They do not measure Basalt throughput or GPU headroom for an extra model. See gate2633.path and pressure.csv.

## December 18 UTC · Paired verification benchmark

On the identical 23ab7dec86 source tree I loaded the old and new wiring implementations in four separate processes in old, new, new, old order. Each process built four default views, tried a narrow two-function proof, ran a full scan, then repeated the narrow proof. Inputs were the real plugin and the same page.look_cards and targets.allin_ratchet candidates. Later requests read the files afresh. Results include contention from a concurrent native verifier.

| Observation | Original | Replacement |
|---|---:|---:|
| Full scan wall times, seconds | 27.074, 29.056 | 23.387, 20.579 |
| Full scan median, seconds | 28.065 | 21.983 |
| Median process CPU for the full scan, seconds | 27.739 | 21.895 |
| Median process high-water memory at the full scan, KiB | 1,468,282 | 1,234,014 |
| Default-view stage median including setup, seconds | 4.589 | 1.519 |
| Median narrow attempt, seconds | 3.784 | 2.803 |
| Duplicate source parses on full scan | 2 | 0 |

All four complete row, skip and status digests matched, prefix d7f255c00b375c384a. The narrow attempt returned false in both versions, retaining the complete fallback. Direct AST comparisons for four real modules across three default policies matched with source locations and the input trees did not change. See .fm-scratch/pairs2647.out, wire2642.py and compare2648. The sample is too small for a p95 or a capacity forecast.

## December 18 UTC · Host sample during verification

At 00:30:22 UTC the Ryzen 7 9800X3D had 8 physical cores and 16 threads. Linux reported 60.46 GiB total RAM, 20.12 GiB available, 12.74 GiB shared memory, zero swap and zero ten-second full memory pressure. The RTX 5070 Ti reported 886 of 16,303 MiB occupied at 3% utilization six seconds earlier. At 00:30:28 the held scheduler used 87.5 MiB of proportional memory, the stopped Claude process 2.14 GiB and the active Claude process 303 MiB. Stopping a process leaves its memory resident. This is a point sample during verification with no Basalt worker identified. It cannot set inference concurrency.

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

### Where the time went

* T-14326, direct calls only. The Sampo transcript reader scanned 1,188 files with 78,572 assistant Bash tool calls in seven days ending December 17 at 19:11 UTC. Deduplicate by message and tool ID, then use scripts/sampo_pipeline.py to count direct next commands. The daily totals ending December 11 through 17 were 75, 108, 25, 89, 8, 4 and 24. That is 333 commands, or 47.6 per day. This sample misses calls from outside those transcripts. It does not measure the separate hook costs in T-14069.
* A private snapshot contained 11,061 task files. The test mounted the repository read-only, isolated the queue and network and swapped only cli.py. Exclude the cold index-building pair. Five alternating warm pairs took 1.793, 1.892, 1.777, 1.804, 1.835 seconds before and 1.270, 1.234, 1.200, 1.229, 1.294 after. Median wall time fell 31.6% from 1.804 to 1.234 s. The output was always 5,825 bytes. Four warm pairs matched exactly. Both versions produced the second hash after one pair crossed a change. Three additional comparisons were byte-identical. These samples do not establish a tail improvement. See .fm-scratch/next2408.json, next2410 and parity2411 in the sibling worktree.
* T-14446. A three-wait fixture went from five scans to two. Full dry previews still took 26.864–60.909 s with no plans. The profile of a 37.822 s preview spent 33.739 s in awaiting_merge, including 26.096 s in 305 lane_clean calls. The second change moves the zero-minute check until there is actually a row to plan. It retains the extra check on a nonempty dry sweep and the live checks on real dispatch. Three subsequent pairs gave 41.719, 24.907, 24.319 s on the old code and 18.918, 24.379, 26.677 s on the candidate. All outputs matched. The first pair includes initialization. The two warm pairs do not establish a stable wall-time gain. See pilot2416, pilot2419 and pilot2423.
* T-14598. In nine alternating synthetic reports of 134 failed classes, the median CPU time for processing the same result fell from 19.368 to 8.818 ms. The report reuses one parse instead of five and reads causes once instead of twice. It labels class counts separately from method counts. This measures the report path alone.
* The site example test had 74 help invocations for 21 distinct verbs on the same build. Local reuse removes 53 launches (71.6%) and checks the help exit status. All nine SiteFeatures tests passed, with 22 CLI launches including the separate help listing. The larger site run reported 99 tests with one skipped. No credit was taken for the skip.
* Cache cleanup at 19:24 UTC removed 631,146 regenerable bytecode files across 583 inactive Sampo lanes. They occupied 35,780,444,160 bytes. Recorded free space went from 21,407,019,008 to 57,179,705,344 bytes during that pass. Together with 5,671,817,216 bytes from the earlier cleanup, the net reclaimed allocation was 41,452,261,376 bytes (38.61 GiB). Free space fluctuates as tests run.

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

## December 17 UTC · Rescoring both windows for complete evidence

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

## December 17 UTC · Testing eight inbox requests against committed repairs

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

I ran scripts/sampo_flow.py with --steps --trees --contracts --inbox --batches against the live Sampo ledger. The private snapshots are flow2114.json and flow2171.json. Task start and close are distinct events. Four additional close attempts yielded three strong completions. Two weak and two subsequently refused closes remain outside the strong count. Task evidence is distinct from post-merge coverage.

The 201 unmerged task refs include 73 missing returns, 51 change requests, 28 outside the index, 21 returned, 17 unbound, 10 stale returns and one acceptance mismatch. The 21 returned refs still need eligibility checks. The inbox fell by eight as the eight contracts entered planning. Five of those are still planned. The unchanged T-13773 comparison moved to verifying. It contributes zero closes.

The full 34aa66eb9b run finished at 14:01:51 UTC. Sampo recorded 35,270 tests, 5,563 groups, 253 failures across 212 groups, zero not run, zero cached and zero joined. It consumed 10,489.8 CPU seconds in 2,052.7 seconds of suite time. The separate private-runtime retry on the same revision passed 207 groups and exposed four other causes in the remaining five. With those causes addressed, all 212 groups passed at 34b947b268 with 1,556 tests in 352.0 seconds. This was a four-slot local run with the runtime setting omitted again and no joined or cached tests. It still accumulated 313 seconds waiting for slots. The private logs are gate2115.path, retake2144.path and retry2163.path. The partial replay cannot certify a whole tree.

## December 17 UTC · After replaying the recovered requests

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

These overlapping windows on 84e56f18bb and deda7b1645 used scripts/sampo_flow.py with steps, contracts, batches, inbox and trees. The scheduler was suspended. The same 384,943,321 recorded tokens include 350,601,479 cache reads. There are 13 unpriced rows and 23 missing token counts. Repair work outside Sampo is excluded. The 20% drop in tokens per strong close is entirely a denominator change. The comparison cannot establish a reduction in spend or predict future daily throughput.

T-5009 and T-5021 passed native completion including 10/10 and 3/3 mutation checks. T-5324 remains rated ok. The two additional strong outcomes recovered existing work. Sampo's records show zero new starts finishing in either window. Four closes in the second window are outside the strong count, two weak and two refused later. This measure of task verification is separate from the strict merged-tree gate, which still has 1,343 pending records.

## December 17 UTC · Queue repair before and after

The rolling day ended at 11:50:07 UTC on 84e56f18bb and at 12:27:29 UTC on a4b613cf01. I used scripts/sampo_flow.py with steps, trees, contracts, inbox and batches. The intermediate reading at 12:12:48 UTC followed the queue change. These are overlapping windows with the scheduler held. Production speed after a restart remains unmeasured.

| Measure | Before | After |
|---|---:|---:|
| Strongly verified completions / closures per day | 8 / 11 | 8 / 12 |
| Verified from 28 new starts | 0 | 0 |
| Step p50 / p95 over 5,910 steps | 62 / 38,676 ms | 62 / 38,676 ms |
| Recorded tokens / closure | 34,994,847 | 32,078,610 |
| Recorded tokens / strong completion | 48,117,915 | 48,117,915 |
| Failed steps | 75 / 5,910 (1.27%) | 75 / 5,910 (1.27%) |
| Repeat admissions / session results | 16 / 38 (42.1%) | 16 / 38 (42.1%) |
| Stalled tasks | 1 | 1 |
| Scheduling units in a cycle | 35 | 0 |
| Affected batches / members | 33 / 228 | 0 / 0 |
| Open batches / scheduling units | 234 / 2,567 | 227 / 2,671 |
| Open briefs / visible inbox | 3,720 / 942 | 3,720 / 942 |
| Unmerged task refs / pending post-merge proofs | 201 / 1,343 | 201 / 1,343 |

The split added one coordination brief. T-5324 then closed. Recorded tokens stayed at 384,943,321 including 350,601,479 cache reads. Dividing the same spend by one more closure accounts for the entire token ratio change. There were 23 rows without token counts and 13 unpriced rows. Two closes lacked strong evidence and two had later gate refusals. The new test, branch and graph results are separate from the daily figures.

## December 17 UTC · 11:05 observation and controlled comparison

The rolling days through 11:05 and 11:24 UTC on 63257a5293 (private flow2031.json and flow2044.json) reproduced the 10:41 measurements below. There were 8 verified closures out of 11, all from older starts, and 0 closures from 28 new starts. The 5,910 timed steps had p50 62 ms and p95 38,676 ms. There were 75 failed timed steps (1.27%), 16 repeat admissions in 38 session results (42.1%) and one distinct stalled task. The 384,943,321 recorded tokens imply 34,994,847 per closure and 48,117,915 per verified closure. Of 631 usage records, 23 lacked token counts and 13 lacked prices. The scheduler was held throughout the comparison.

**Startup cost in the scheduler.** Four offline runs of `python3 scripts/sampo_trial.py --count 100 --batch 25 --width 3` used the same trial and reporting code in read-only checkouts. Three workers ran concurrently at peak. In each run the scripted worker had to record a failing check, commit a correction and pass the check. All 100 launches matched verified tasks and committed values in each run. There were no stalls, retries or unmatched launches.

| Checkout and initial bytecode | Total seconds | Seconds inside the four scheduler runs |
|---|---:|---:|
| 63257a5293, none | 398.841 | 349.455 |
| da0816daad, none | 406.299 | 352.156 |
| da0816daad, 13 changed modules only | 245.907 | 213.937 |
| da0816daad, prior test checkout with unmeasured cache contents | 103.212 | 97.116 |

The cold candidate took 1.9% longer than the cold baseline. Precompiling just the changed sources reduced elapsed time by 39.5% against the cold candidate and 38.3% against the cold baseline. Compilation took 0.932 seconds outside the timer. Each configuration ran once. The old checkout and the 13-module run used CPUs 4–6 and 12–14. The cold candidate used 0–2 and 8–10 and overlapped portions of both runs. Load varied. The prior test checkout is a separate observation with unknown cache coverage. These fixtures do not measure coding quality, token use or production throughput.

A separate experiment on a private copy timed 20 fresh Python processes per condition after a warm-up. Importing core, cli, lanes, serve, train and fmguard with bytecode writes disabled took 891.1 / 967.4 ms at p50 / p95 without bytecode, 766.3 / 920.8 ms with 759 unchanged modules compiled and 165.9 / 167.7 ms after compiling the remaining 13. Those 13 took 1.027 seconds to prepare and reduced median import time by 78.4%. All 13 passed the bytecode guard.

| Same controlled input | Earlier behavior | Repaired behavior |
|---|---:|---:|
| Duplicate incoming path occurrences within the first group from 18 conflicted returns | 4 among 6 starts | 0 among 5 starts |
| Returns counted against resume capacity in a 21-return input | 10 | 1, the unknown checkout |
| Commands through a crash before receipt 7 of 1,343, then restart | 14 | 7 |
| Changed task and rebuilt record wrongly credited, in two separate cases | 2 | 0 |
| Stale resolver plans reaching the model stub | 2 of 2 | 0 of 2 |
| Eligible usage records retained with out-of-range message clocks and valid session clocks | 0 of 4 | 4 of 4 |

The path trial uses the 18 real Git tips, sorted by task ID and offered together to a six-slot simulation. Nine were marked with a live conflict stop. The resume replay used the 21 real returned briefs, including the three outside that conflict group. Its first lookup took 1,458 ms and two cached lookups took 20 and 21 ms. The remaining tests use controlled data. No timed agent step, paid call, token reduction or daily throughput improvement is inferred from the trials. The receipt replay has the live counts of records, tasks and extra checks. It omits the 870 records with reconstruction history, which must still get a fresh check.

## December 17 UTC · 10:41 live census and independent recovery experiments

Using scripts/sampo_flow.py with --start 2026-12-16T10:41:00Z --end 2026-12-17T10:41:00Z --trees --tests --steps --contracts --inbox --batches on 4a59b107a8 gave the same results as at 10:08. The private snapshot is flow2008.json. The scheduler was held. The live measurements cannot quantify the effect of the repair.

| Rolling 24 hours | Dec 14 at 23:30 | Dec 17 at 10:41 |
|---|---:|---:|
| Verified completions / completions | 10 / 37 | 8 / 11 |
| Step p50 / p95 in ms | 111 / 96,773 | 62 / 38,676 |
| Tokens per completion | 7,097,751 | 34,994,847 |
| Tokens per verified completion | 26,261,679 | 48,117,915 |
| Failed timed steps | 294 / 38,769 (0.76%) | 75 / 5,910 (1.27%) |
| Repeat admissions per session result | 54 / 121 (44.6%) | 16 / 38 (42.1%) |
| Distinct stalled tasks | 11 | 1 |

The new-start cohort had zero completions from 28 launches. Of 3,720 open briefs, 138 were blocked, 232 active, 68 verifying, 1,583 planned and 1,699 captured. The 942 visible inbox entries include 17 with criteria and 19 with steps. The 201 unmerged branches break down into 73 missing a return, 51 with changes requested, 10 stale returns, 21 returned, 28 outside the index, one acceptance mismatch and 17 unbound. Do not sum queue, inbox, branch and verification counts.

**Controlled workload.** The 1,343 merge records model 1,244 distinct tasks. A total of 43 records owe the same six extra commands. All checks read a synthetic packet from the final revision. Each invocation of the test starts from an empty disposable repository. The private batch1989 run on c04fb3b9fe took 3.390 s for pm_run. The equivalent batch2001 run on adf38b6aaf took 3.837 s. The increase was 0.447 s (13.2%, one observation per build). Both ran seven commands. Volumes match the live queue, test cost and task quality do not.

The original crash1990 experiment raised before event 257 and ended with 1,343 green rows and 1,342 receipts after retry. The new exception replay recovered all 1,343 in 3.894 s. The hard1995 child exited with status 77 after writing 257 green rows and 256 receipts. The parent recovered all 1,343 in 5.298 s, seven total check commands and one eligible tip. A third call produced no new event. Reproduce the workload and check all task/merge pairs with `python3 scripts/test_sampo_receipts.py -v` on Linux. The two tests took 10.410 s including setup.

**Verification cost.** The long private run at 4a59b107a8 took 3,928.9 s wall and 14,639.3 CPU seconds for 35,030 tests with five workers. It started 807,383 Git processes and 83,477 fm processes. It failed in 230 classes, including namespace setup failures. Of 797 distinct failing methods, 33 installer methods were covered by the separate 47-case installer pass. Replaying the other 764 on 2121ba37f8 with root ownership mapped correctly took 209.5 s and left 15 failing classes. The 524-test shape and verification selection on 59e80684ba passed in 173.7 s. The separate installer run on that build passed in 138.650 s. The combined ab4cfee372 replay then passed 1,237 tests across 263 classes in 229.0 s with four workers and 982.1 CPU seconds. It included all 764 non-installer failures, widened the 15 affected classes and ran related tests. See native2005.path and sel2005 in the sibling checkout’s private scratch folder. These revisions and selections overlap.

## December 17 UTC · 10:08 snapshot and repair replays

The same seven rolling metrics as 09:56 below were observed at 10:08 UTC on 4a59b107a8 (flow1971.json). The scheduler remained paused. There are 201 unmerged task refs including 21 with a matching return but no acceptance. No branch had aligned acceptance, review and return without requested changes.

* Consolidated briefs (all open statuses) numbered 330. They cited 1,769 different original IDs. Each was traceable through its drop record. Of 304 briefs without steps or criteria, 271 met the standard plan-fill field rules in a read-only simulation. Of 26 with partial criteria, 21 were planned and five already active or verifying. Fifteen of the 21 met the same field rules. These counts precede other holds such as ownership.
* Replay the 21 partial planned briefs through serve._folded_hints with need_files=False, using the original Sampo task directory, before and after 77cbd4cc74. Goal snippets went from zero to 23 for 13 briefs. Fourteen of those snippets belong to briefs meeting the fill rules. No commands, approvals or completion credit transfer.
* Compare core.derive_scope from e72bb49562 and cb50a43d35 on the same in-memory tracked index. Use a brief with one run.py criterion each for test_serve, test_cpu, test_train, test_pm_reopen, test_memory and test_core. With 22,746 indexed files, 35 process CPU samples gave medians 9.3848 → 0.2936 ms and p95 11.0119 → 0.4540 ms. Both produced the same six paths. On a separate single pass over all 1,989 open Sampo briefs with no explicit scope, CPU fell 2.800 → 1.151 s. Only three results changed. T-13857 gained its correct test folder. T-13772 and T-13773 name a literal LANE directory absent from the tree and no longer infer files in a different directory. None of these measurements ran the commands.

## December 17 UTC · Queue and verification at 09:56

At revision 4a59b107a8 the same 24-hour measurement still had 11 closures and eight verified closures. None of the 28 new starts closed. The 5,910 timed steps had a median of 62 ms and p95 of 38,676 ms. There were 75 errors (1.27%), 16 readmissions per 38 session results (42.1%) and one distinct stall. Attributed tokens per closure were 34,994,847 or 48,117,915 per verified closure. These are paused-window ratios. REPORT.md compares the original window and the controlled tests. Repeat the command below with 09:56 in both timestamps. The snapshot is in the sibling integration checkout under .fm-scratch/flow1948.json.

The open index has 3,720 open briefs. Counting the 26 deferred briefs gives 3,746 nonclosed items. There are 942 visible inbox entries, 201 unmerged task refs, and 1,343 pending post-merge records. The populations overlap. Do not add them.

The read-only named-test inventory in .fm-scratch/audit1921.path found 365,184 method references, 25,426 different methods and 339,758 overlapping references (93.0%). This is potential overlap within a single tree. It does not count executed retries. Of 3,746 briefs, 818 have all criteria selectable, 294 some, 607 none and 2,027 have no rows. Unsupported commands and missing selectors earn no credit. Reproduce in an isolated checkout with `python3 scripts/sampo_queue_checks.py <Sampo-state> --scope open` without the run flag.

The live ledger sample for T-5121 uses the last close, drop or batch completion per task and the 11,059 current Sampo task files. Of 629 duplicate examples on the prior reader, 386 paired the dropped task with a review ticket even though the reason explicitly named a different target. Replay only the identifiers by replacing the output text function with the task ID in an isolated process. Neither prompts nor the ledger belong in version control.

## December 17 UTC · Paused observation through 08:40

The same 24-hour query ending at 08:40 on ba44b2f1c2 produced the December 17 column immediately below again. Its 11 closures included eight verified ones. None of 28 newly started tasks finished. All eight verified closures came from older work. There were 384,943,321 attributed project tokens, including 350,601,479 cache reads. Thirteen cost rows had no price and 23 lacked usage. The ratio includes verification, reviews and unfinished work. It is not the bill for one builder.

The 1,097 retained test runs used 248,889.51 CPU seconds. Of these, 347 unsuccessful runs accounted for 201,154.36 seconds (80.82%). The verification inventory contained 1,342 pending records over 1,321 distinct trees. Twenty-five of 68 verifying briefs reported pending commit. All 25 branches were reachable on the build. Thirteen had a matching pending merge and twelve lacked the expected merge identity. The open index had 3,720 briefs including 1,699 captured. The inbox view showed 942 captures. These groups overlap.

Reproduce from the Sampo checkout with `python3 scripts/sampo_flow.py --start 2026-12-16T08:40:00Z --end 2026-12-17T08:40:00Z --steps --tests --trees --contracts --inbox --batches`. Fields ending in `_now` read current state. The snapshot is in the sibling integration checkout at .fm-scratch/flow1849.json. REPORT.md separates controlled before/after measurements from the still outstanding unattended day.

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

## Rolling day ending December 17 at 07:27 UTC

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

### Controlled unattended exercise

At 058b2d2e15 the network-isolated invocation `python3 scripts/sampo_trial.py --count 200 --batch 50 --width 2` completed 200 scripted tasks in 426.833 s. Each had acceptance evidence and committed output. Four groups of 50 at width two took 101.207, 101.299, 103.546 and 90.040 s of worker time. No unmatched work, stall or retry was reported. The test does not exercise real model reliability, independent review latency or a full live day. Do not project its rate onto the real queue.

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

## December 17 UTC · Closure and generation measurements

During the 24 hours ending 01:19 UTC, five of six distinct closures were verified. The comparable reference day ending December 14 at 23:30 UTC had ten verified tasks. The timed tool p50 and p95 were 58 ms and 35,659 ms, from 111 ms and 96,773 ms. The later ledger recorded 261,868,086 tokens, averaging 43,644,681 per closure or 52,373,617 per verified task. The reference averages were 7,097,751 and 26,261,679. Tool errors were 61 of 5,120 (1.19%) from 0.76%. Readmissions were 13 of 27 (48.1%) from 44.6%. One distinct task stalled, down from eleven. These short, overlapping observations include maintenance. All five verified tasks started before the window or had no matching launch. None of 21 newly launched IDs had a verified delivery.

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

### Reproducing the snapshot benchmark

Run from each checkout using the same available CPUs. The benchmark creates its own temporary project and avoids reading a real ledger.

```sh
PYTHONPATH=plugin/lib taskset -c 5,13 nice -n 19 python3 -B - <<'PY'
from hashlib import sha256
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import monotonic, process_time
from types import SimpleNamespace
from unittest.mock import patch
import json

from sampo import core, kalevala, measure, scorecard

exclude = set(measure.EXAM) | set(measure.PROJECT) | set(measure.MOONS) | set(measure.REACH)
exclude |= set(measure.EXPRESS) | {"week-landed", "generation-landed-share"}
readers = {k: v for k, v in measure.MEASURES.items() if k not in exclude}
raw = json.dumps({"ts": "2026-12-16T00:00:00Z", "event": "noop", "data": {"v": "a" * 272}})
with TemporaryDirectory() as folder:
    Path(folder, "ledger.jsonl").write_bytes((raw + "\n").encode() * 40000)
    project = SimpleNamespace(dir=folder)
    with (patch.object(kalevala, "_card_inputs", return_value={}),
          patch.object(scorecard, "compute", return_value=[]),
          patch.object(measure, "MEASURES", readers),
          patch.object(measure, "_line_count", wraps=measure._line_count) as counts,
          patch.object(core, "ledger_tail", wraps=core.ledger_tail) as tails):
        cpu, wall = [], []
        for _ in range(4):
            counts.reset_mock()
            tails.reset_mock()
            start, begin = process_time(), monotonic()
            result = kalevala._inputs(project)
            cpu.append(process_time() - start)
            wall.append(monotonic() - begin)
        print(median(cpu[1:]), median(wall[1:]), counts.call_count, tails.call_count)
        print(sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()[:16])
PY
```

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

## First publication snapshot

The rolling day ending December 17 at 00:30 UTC includes about 94 seconds on the new build. It is too early to measure a live gain. Use the earlier baseline below for context. No agent or trace text is needed to reproduce the report.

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

## Follow-up window ending December 16 at 23:55 UTC

|Observed measure|24 h ending Dec 14 23:30 UTC|24 h ending Dec 16 23:55 UTC|
|---|---:|---:|
|Distinct verified completions|10|2|
|Timed tool p50 / p95 in ms|111 / 96,773|57 / 32,672|
|Project tokens per done ID|7,097,751|72,767,270|
|Project tokens per verified ID|26,261,679|109,150,904|
|Explicit timed tool errors|294 / 38,769 (0.76%)|49 / 4,545 (1.08%)|
|Readmissions per session outcome|54 / 121 (44.6%)|11 / 20 (55%)|
|Distinct stalled IDs|11|1|

The first column of numbers is the original reference day. The second covers a suspended period followed by about seven hours of operation. It precedes the candidate on repair/sampo-flow. Ordered evidence, deduplication and a later refusal govern the close count. Run the following in the live Sampo checkout for the second interval. The command is read-only. Live queue fields and retained test records can change after capture.

```sh
python3 scripts/sampo_flow.py --start 2026-12-15T23:55:00Z --end 2026-12-16T23:55:00Z --steps --tests --contracts --inbox --batches
```

* Three distinct close IDs and two verified, with 218,301,809 recorded project tokens including 200,653,673 cache reads. Worker time has 17 measured observations with p50/p95 of 2,671,817 / 3,608,109 ms. Older duration rows include the hold. Limit comparisons to the same clock. No claim of faster model generation.
* 614 recorded test runs, 397 green and 217 unsuccessful (35.3%). A total of 23,827 jobs did not start. The 40,350.8 seconds of reported wait across 583 measured runs overlap. Timing is attributed by retained run, including work that started earlier. 93 review runs recorded 72,308,267 tokens. Do not add those to the total again.
* The separate resumption window from 16:57 to 23:55 shows 145 admission refusals at the unmerged cap and 26 review escalations sharing digest 366e666db38e. This identifies an incomplete search or read. Older rows do not identify the particular unavailable tool or every unsuccessful attempt. Current counters separate escalations from newly tagged attempts.
* At 00:06 UTC December 17 the cached 69ad2443f7 inventory showed 184 ahead, 112 clean, seven clean with exact-tip acceptance and eight dirty with an acceptance stamp. Three of the seven had conflicts in a separate bare Git merge simulation. T-14554, T-14601, T-14620 and T-8640 were textually compatible. No proof of a passing merge follows from this simulation. The verifier had 1,305 pending records across 1,211 distinct task values and 870 requeued. The inbox snapshot had 917 captures and 17 with criteria.

## Original reference day

UTC half-open day ending 2026-12-14 23:30. Source is the live foreman-4a056f ledger, events, queue log and current lead transcript. Use the delivery audit below for throughput. Count IDs once for throughput, event occurrences for load. Time percentiles use sorted observations. See REPORT.md for follow-up.

* 114 lane starts (113 tasks), 121 session outcomes (91 tasks), 168 task_done rows (85 tasks), 79 last rated strong, five ok, one weak. 52 strong IDs also have a positive-run zero-failure finish and gate_passed in-window. This is a corroboration proxy, not an ordered proof chain. Investigate the other 33 before trusting them. 2,645 task drops include bulk triage. 11 distinct run_stalled, 54 unfinished readmissions (44.6 per 100 session outcomes), 1,118 run_resume on 625 IDs. The latter counts reservations.
* 38,769 timed tool steps p50/p95 111/96,773 ms. 294 explicit ok=false (0.76%, 8,116 cumulative seconds), 452 separate tool_fail events. 160 indexed lane starts from creation 44,143/2,866,191 seconds (open snapshot, repeated index entries possible). Only 25 done IDs report integer minutes, 15/61. Lead b5c37 user/tool-result to next assistant record 3.241/11.124 s (4,290 gaps including orchestration). No isolated API clock.
* 3,953 distinct lead message IDs, last usage per ID including cache reads and writes, 1,606,202,249 tokens or 18,896,497 per done ID as shared lead overhead. Input p50/p95 409,716/695,660. The top-level token field summed to zero. The nested use breakdown below recovered most of the accounting. Full cost and irrelevant fraction remain unknown. No semantic labels. 524 repeats among 6,432 red command rows by task and exact command, 97 keys at least three times. 1,096 repeated task/park notes, 41 keys at least three times.
* Error inventory by event family, overlapping. Red commands 6,432 include search misses. Wasted turns 2,909 (1,919 guard refusals, 781 refused commands, 81 retried, 76 usage, 47 workaround, five other). Gate refusals 1,158 (579 audit, 88 acceptance gaps, 86 commit, 405 other). Lane refusals 564 (340 unmerged, 224 builders). Plan refusals 135, pilot exceptions 116 across 58 IDs, pilot retries 20, 13 exhausted, 12 guard unread, seven start refusals, four lease blocks. Counts measure processing cost. No reliable per-cause seconds or exhaustive unstructured traceback attribution.
* 16 CPUs, load 83.26, RAM 53/60 GiB used, no swap. GPU 2%, 3,133/16,303 MiB, no evidence of repeated loading. 572 pool samples, 230 at eight, 107 at seven, 174 at three. All-host hook latency below vs above two load per CPU 111/1,330 vs 181/2,032 ms. The two overlapping caches yielded 468 active entries. Deduplication gives 234 active tasks and 79 without a lane. Missing lane is only a proxy for missing owner.

## Delivery audit

**10 verified deliveries per day** is the final baseline under the conservative audit. At 23:47 the 85 unique close attempts mapped to 37 done, 42 verifying, three active and two blocked in state/projects/foreman-4a056f/tasks. The initial machine-pass check accepted 84 current briefs, including all 37 done. Ten of the 37 also had the complete ordered trace below. A missing trace does not establish a false completion. Older ledger rows lack close_status so historical reports depend on the brief state at read time. New rows encode it directly.

The project spend log includes 262,616,792 tokens under use across 512 rows, including 248,460,894 cache reads (94.6%). That gives 7,097,751 project tokens per done task and 26,261,679 per ordered verified delivery. 84 rows lack usage and 74 lack prices. Recorded spend was $20.812. Do not add the separate lead sample because accounting boundaries overlap. The after window and full comparison are in REPORT.md.

## Ordered audit and the 500/day target

Replaying scripts/sampo_flow.py with --start 2026-12-13T23:30 --end 2026-12-14T23:30 --steps initially gave 23 of 85 before checking delivery status. Require a close gate, then a finish with positive runs and zero failed, then the last strong task_done for each ID. A touch, focus, new lane, reopen or refused gate invalidates prior proof before a close. This conservative interval measure undercounts reused checks and proof from before the window. It cannot establish semantic correctness. 124 launches, 1,118 charged resumes. Live postmerge directory at 23:41 contained 1,303 pending records and one running. At 500 verified/day we need one every 172.8 seconds across all workers.

## Before and after

|Measure|Day ending Dec 14 23:30 UTC|Dec 14 23:44:14–23:54:18 UTC|
|---|---:|---:|
|Delivered with ordered proof|10/day|0 in 604 seconds, no daily estimate|
|Step p50 / p95|111 / 96,773 ms|454 / 28,446 ms|
|Project tokens per done ID|7,097,751|Undefined, 12,275 tokens and zero done|
|Project tokens per verified delivery|26,261,679|Undefined, no verified deliveries|
|Explicit timed tool errors|294 / 38,769 (0.76%)|1 / 303 (0.33%)|
|Readmits per session outcome|54 / 121 (44.6%)|0 / 0, undefined|
|Distinct stalled IDs|11|0|

The second column of observations covers deployment while the old scheduler was still in its startup sweep. The user then requested suspension. This is not a post-restart performance test. See REPORT.md for controlled measurements and limits.

## After repair in isolation

The 100-candidate replay stopped all pre-launch debits. The 16-lane inspection median fell 37%. Ancestry for the 1,303-record pending queue fell from 1.939 s to 0.018–0.020 s with identical answers. Four simulated rounds with 5,000 refusing tasks and JSON handoffs produced exactly two readmissions per task, one escalation each and zero fourth attempts. None of these measurements represents live delivered work.


## Pipeline replay

The [21-day study](PIPELINE.md) is a separate window. Of 895 initially Haiku-routed worker IDs, 464 relaunched and 539 met at least one refusal. The revised single-task planner list used 11,690,864 characters in the 608-task comparison, down from 17,910,973. Observed task/path pairs included rose from 1,530 to 1,653 of 1,856. Treat these as offline input measurements. The hold continues, so no second production day can yet be compared.

## Launch cohorts, cost and errors

The refreshed day and 21-day replays end at 2026-12-14T23:30:00Z. Run scripts/sampo_flow.py with --steps, that --end and either 2026-12-13T23:30:00Z or 2026-11-23T23:30:00Z as --start. Running time is summed worker occupancy and overlaps across agents.

|Measure|Day|21 days|
|---|---:|---:|
|Launch events / distinct IDs|124 / 92|1,825 / 1,015|
|Launched IDs with a done event and done status / with ordered proof|1 / 0|231 / 11|
|All IDs attempting closure / done / ordered proof|85 / 37 / 10|1,264 / 1,012 / 27|
|Session observations / cumulative minutes|121 / 5,503.4|3,027 / 111,372.6|
|Median / p95 session minutes|57.9 / 67.2|36 / 61.8|
|Sessions at least one hour|60|897|
|Review calls / missing tokens|189 / 0|6,613 / 154|
|Review tokens / cache reads|152,696,334 / 126,472,950|10,490,900,369 / 8,743,880,734|

All ten audited deliveries on the day lacked an observed launch in that window. Older work, other paths and missing events can contribute. The ordered trace deliberately undercounts prior passes. The old run_session events lack a stop reason. Corresponding session headers in state/logs/run-foreman-4a056f.log show 53 exits with a final usage envelope, 67 without an exit code and one exit 143. 68 of 121 builder spend rows lacked token counts. The 53 known rows account for 213,475,049 tokens. No historical worker session hash joins were available. The old separate review_cost stream reported $8.867292 that day. Future project-tagged totals can already include those reviews. Do not add streams by default.

### Cost of failed tools

The original step series above counts kind=tool. hooks.py records separate kind=tool_fail calls and also marks a successful shell call false when Sampo itself refused the work. All 746 false rows had durations. This gives 746 / 39,221 observed negatives (1.90%), including 22 expected answers such as a search miss. Excluding those leaves 724 / 39,221 (1.85%). Keep these separate from the original refusal rate of 294 / 38,769. The new --steps inventory retains every group, including unclassified records. Times overlap.

|Observed outcome|Count|Cumulative seconds|
|---|---:|---:|
|Exit 143|115|44,759.731|
|Finish or close refusal text|78|5,799.787|
|Other exit 1|128|3,638.595|
|Other Sampo refusal|216|2,316.429|
|Expected negative answer|22|893.519|
|Timeout text or exit 124|12|323.846|
|Exit 2|39|72.620|
|Busy|1|60.153|
|Missing resource or invalid input|90|5.663|
|Other exit codes, resource limits, unknown|45|8.426|

55 of the 115 exit-143 calls ran at least 590 seconds. The observed exit is consistent with termination. It cannot identify who stopped a process. The hook retains only the first 120 characters of an error, so some causes are irrecoverable. The inventory classifies symptoms, not every underlying defect. There are 29 unknown rows.

## Isolated delivery trial

At f5640277b2 the real serial fixture path processed 500 scripted changes across 20 fresh Git repositories in 396.357 seconds including setup and the separate readback. The runner accounted for 343.447 seconds. Each group had 25 launches, 25 returns with zero exit, 25 strong ordered closes, zero retries, zero stalls and no outstanding launch. The check failed before the repair and passed afterward. Each committed blob was independently read from HEAD. These temporary Sampo fixtures had no paid model usage. They provide no post-repair production token rate or daily throughput.

## Inside the verification queue

The same UTC day was queried with `python3 scripts/sampo_flow.py --tests --start 2026-12-13T23:30:00Z --end 2026-12-14T23:30:00Z`. The retained Sampo CPU journal a8ba6251713c6cfe.cpu.jsonl starts at 04:38:46.928 UTC on the 14th. The 1 MiB file rotates. The following is a partial sample, with overlapping wall times.

|Origin|Runs|Successful|CPU seconds|
|---|---:|---:|---:|
|Builder|2,333|1,450|261,839.44|
|Land|31|5|16,807.00|
|Verify|26|0|9,995.30|
|Total|2,390|1,455|288,641.74|

935 unsuccessful invocations (39.1%) used 221,957.95 CPU seconds (76.90%). An unsuccessful run may reveal a real defect. The time is an upper bound on recoverable cost. Invocation wall p50/p95 using lower order statistics was 30.7/486.7 seconds. Recorded counts were 208,515 fresh and 47,427 cached tests. Of 166 successful invocations with no fresh tests, 165 report cache hits. None of these invocations alone counts as a delivered task.

The richer retained run records cover only 145 runs. At least one thread waited during 4,091.2 of 7,564.9 cumulative wall seconds. Other threads could still work. The only retained full run (05:36:25 UTC) spent 1,496.4 of 1,540.7 seconds with a waiting thread, consumed 8,529.92 CPU seconds, reported 112 failing classes and cut 16,024 jobs. Historical admission time is unknown. The 26 verify calls span 13 pairs on 13 trees. A common cause for every failure cannot be established.

## Smith sample and isolated comparisons

The archived Sampo Smith event streams contain 43 verify events through November 25. Eight passed, 19 exited 1, seven exited 124 and nine exited 4 with project lock denial. Starting at **00:00 UTC** November 23 through the baseline cutoff, all nine recorded checks had the lock error. This window starts earlier than the 21-day route replay. One malformed row had no reliable date. The four affected task journals report 5,090,671 call input and output tokens across all work on those tasks. Avoidable spend is unknown.

|Controlled observation|Before|After|
|---|---:|---:|
|Smith one-edit fixture|Recorder exits 4, unnecessary repair|Recorded failure then success, zero repairs|
|Fresh checkout, inherited checks|6 cases red in 224|225 green at 7e2daa0db6|
|Fresh checkout, expanded checks|15 cases red in 128|132 green at 48b84cbbd0|
|State inventory peak KiB|910,360|143,592|
|Private terms review peak KiB|914,592|147,268|
|Identical inherited cases across five fixtures|46 duplicates in 127|81 distinct cases, zero duplicates|
|Unstarted jobs requesting a CPU slot after expiry, simulated|16,024|0|

Both full checkouts used selected classes and isolated runtime directories. Additional regressions changed the denominators. No production day has been measured on the repaired runner.

## Close-path sample, December 15 UTC

The baseline window still ends on December 14 at 23:30 UTC. In state/projects/foreman-4a056f/ledger.jsonl the 579 close:audit refusals divide into 321 missing reviews across 83 IDs, 169 stale reviews across 38, 27 requests for changes across seven and 62 missing audit arguments across 24. IDs overlap. There were 154 distinct task and reason pairs, one repeated seven times. Separately, 56 of 86 close:commit refusals also named a missing audit argument. These 118 rows may describe the same attempts at different gates.

At 46ee6f0e64, git rev-list --left-right --count main...foreman/build returned 0 and 14,780. Of 49 briefs marked verifying, 25 had a latest exact close mark saying a commit was owed. All 25 branch tips were ancestors of foreman/build, none of main. Thirteen matched a first-parent merge by task and second parent with a pending postmerge record. Twelve had no matching merge. Reachability alone earns zero deliveries.

In the retained part of the same day, 26 unsuccessful verify invocations in 13 same-tree pairs used 9,995.30 CPU seconds. In 12 pairs the second ran exactly 12 fewer tests with no cache hits. The CPU rows do not identify the failures or prove the runs redundant. One retained cut at 05:36:25 UTC reported 112 failures and 16,024 unstarted jobs. The retained subset cannot establish the full set of causes.

The 24-job isolated selection at 46ee6f0e64 ran 222 tests, failed 18 cases across nine classes and took 430.0 seconds wall and 280.1 seconds CPU. At 8657b5202d the same selection including two additional tests passed 224 of 224 in 157.0 seconds wall and 298.0 seconds CPU. This measures fixture and check reliability only. No new live window exists under the hold.

With candidate integration settings and all 25 outstanding verifying markers, the read-only _integration_wait loop took 17.2587 seconds at 7f810d6373. Of that total, 16.9538 seconds were in _trunk. Two otherwise identical replays using the direct ref reader at 693407eb3c took 0.3192 and 0.2732 seconds. Both produced the same 13 waiting and 12 unmatched outcomes. The test used an empty home, no lazy Git fetching, the original build refs and a separate candidate settings file. It excludes loading the task list and checks no code.

## Verification capacity and delivery, December 15 UTC

The read-only recount after the verifier changes used the original day and returned 10 verified deliveries, 85 close attempts and 11 stalled IDs. Held state still has 1,303 pending merges (873 requeued), one running record, 49 tasks verifying and 25 pending commit markers. Thirteen markers have a matching pending merge and twelve lack a matching merge. No holds from the new verifier have run on production. The earlier before and after table remains the last live observation. There is no new production latency, token, error, retry or daily throughput observation under suspension.

A retained whole test record at 2026-12-14 05:36:25 UTC has origin builder and an explicit 1,500-second deadline. It ran 2,027 tests, reported 112 failures and left 16,024 jobs unrun. The elapsed figure was 1,540.7 seconds including 1,496.4 seconds of reported waiting. Other builder runs on December 12 at 22:36:58 UTC and December 13 at 09:15:24 UTC left 14,327 and 11,036 jobs unrun. These prove incomplete runs exist. Their origin prevents attributing them to the postmerge timer.

The latest local replay of the retained timing file with the changed test inventory gave 4,512 known classes, 789 estimated at the recorded median, and 80,689.6 aggregate job-seconds. At 16 and 2 slots the simple divisions yield 5,043 and 40,345 seconds. The amended runner reports this with `python3 plugin/tests/run.py --estimate` in the owning checkout. This is a sizing estimate. Waiting, old timing entries, unobserved classes, concurrent work and changing load all matter. It does not predict actual CPU consumption.

|Controlled comparison|Before|After|
|---|---:|---:|
|Invalid receipts getting release credit in strict mode|7 of 7|0 of 7|
|Extra shape and full invocations on the same eligible tree|2|0|
|Test commands on an interrupted two-merge batch across two immediate starts|5|1|
|Complete receipts on a strict single merge with an empty partial selection|0|1|
|Deterministic launch error attempts|3|1|
|Diagnostic timeout at simulated load factor 40|36,000 s|2,700 s|
|Parallel worker test class, independent test harnesses|481 s reported by the suite|41 passing tests in 148.306 s in an isolated direct run|

The direct class timing comparison changes harness and load. See the end-to-end follow-up for a comparison under run.py. The direct run had a fake worker and no real inference. The synthetic retry trials exercised failure isolation. No simulated tasks or recovered proofs count toward 500/day.

## End-to-end follow-up

A two-worker replay of three committed fixes produced three successful worker exits and **zero verified deliveries** before 9f5fc3714a. After the handoff correction the same trial produced three exits, three verified deliveries and all three retained files in HEAD. The [width experiment](PIPELINE.md#a-committed-fix-could-miss-the-integration-queue) then verified 32 of 32 across four widths. No task in either experiment contributes to the live day. A second run under Sampo's own test harness on 96c649f175 timed the Parallel class at 140 seconds versus 481 on 3b1155af41, down 70.9%. The older class hit the vicinity of its time budget. Its full-suite verdict remains pending. These were separate low-priority runs and had different test mixes.

## December 15 controlled retest

The live before and after windows above are unchanged. The maintenance hold rules out a new production day. At 9d5b32855f the parallel trial launched, landed and independently checked 500 scripted tasks in 616.081 s. Errors, retries, stalls and false done counts were all 0/500. Scripted workers made no model calls. Cost per production completion and live step latency remain unmeasured after the hold. In the 500 collected launch-to-verifying intervals p50 and p95 were both 1 s, with timestamps rounded to seconds. In the 484 fully sampled creation-to-done intervals p50 was 16 s and p95 was 26 s. The complete pass count comes from the batch-end assertions, independent of the sampler.

|Same machine|Before retiring stale jobs|After cleanup and unloading models|
|---|---:|---:|
|Available host RAM|7.7 GiB|23–24 GiB|
|RAM-backed /tmp space used|17 GiB|11 GiB|
|Free /tmp inodes|25,324|about 377,000|
|Paused process count|395|235|
|Unique paused resident memory|17.7 GiB|6.4 GiB|
|Self-gate extraction peak RSS, median of three|143,720 KiB|25,136 KiB|

The controlled local model comparison in [LOCAL_EVAL.md](LOCAL_EVAL.md) used 1,216 tokens per solved function in plain mode and 950 with a separate failing example and tighter output instructions. These units cannot be compared with full development-task tokens.

## Brief timing under an expired budget

Five M-tier briefs per arm, in private offline clones with 653 additional detached Git worktree registrations, a shared fixture of 3,839 tracked plugin files and two open criteria per brief. The large suite continued separately at low priority. The timer wrapped builder_brief only. No criterion command ran. Inputs had valid interpretation and approach sections, approval, a step, and an already expired verification deadline. Neither arm closed a task.

|Code|Seconds per brief|Median|Scratch checkouts|Unstarted criteria presented as failures|
|---|---|---:|---:|---:|
|f71c2d7ac2|0.7692, 0.7082, 0.6838, 0.5857, 0.5884|0.6838|5|10|
|51f57799ca|0.2854, 0.1792, 0.1890, 0.1866, 0.1874|0.1874|0|0|

This 72.6% reduction applies to a spent deadline. The extra registrations used --no-checkout. The original 444-second brief ran amid active builders with a different machine load and checks. That incident has not been reproduced.

## Ledger report cost on December 15 UTC

A synthetic ledger held one land_train event followed by 300,000 unrelated rows (300 blocks of 1,000, cycling through 40 event names). In five paired fresh Python processes, alternate e7577109f2 and a9a5ab3df6, with bytecode available and an empty index each time. Time train.last_land after writing the fixture and check that the old landing is still returned. RSS includes interpreter, fixture and lookup, excludes filesystem cache.

|Median of five|Before|After|Reduction|
|---|---:|---:|---:|
|Cold index and lookup|427.1 ms|356.1 ms|16.6%|
|Peak process RSS|109,044 KiB|37,808 KiB|65.3%|
|Eight different queries with a disk index|116.7 ms|0.4 ms|116.3 ms|
|Same eight after appending one event|117.5 ms|0.4 ms|117.1 ms|

The second experiment repeated five groups within one process, clearing the row memo before each group. Query land_train, ship_done, gate_refused, run_lane, accepted, pilot_changes, plan_refused and pilot_review separately. Verify the new run_lane after appending. The first improved group took about 14 ms to decode the offsets. Later groups can reuse offsets. Most queries have no matches, so these times describe index handling. They cannot predict total time for large reports or generation.

A separate 400-row fixture replaced one interior event without changing file size or either boundary. Old cached counts stayed at 80 captures and 80 touches. Correct counts were 79 and 81. The corrected reader compares source metadata in memory and on disk. Growth still assumes an append-only log with boundary checks. An edit combined with an append between observations can evade that assumption.

## Planning and hook workload on December 15 UTC

Using the built-in hook payloads, a synthetic Git repository and an isolated home without network, start with bench_hooks._scratch_project (21 tasks). The larger set adds copies of a planned task with unique IDs up to 14,500. Mark just the copies through T-13000 done, for 12,979 older closures. They have short bodies, no model activity and no real user text. Run one profiled call to warm the fixture, then launch a fresh interpreter per call. This measures the impact of queue size, without live worktrees or the historical load spike.

|Hook wall time in ms, median / nearest-rank p95|21 tasks at 479ca93839, 25 calls|14,500 tasks at 479ca93839, 12 calls|14,500 tasks at 699febe0c4, 12 calls|
|---|---:|---:|---:|
|UserPromptSubmit|94.67 / 103.42|341.34 / 391.21|250.27 / 256.65|
|SessionStart|117.36 / 129.19|443.18 / 476.63|380.18 / 412.14|
|Stop|98.90 / 106.46|252.45 / 261.63|262.55 / 278.82|

On the initial profiled call, the number of full listings went from two to one at prompt intake, seven to four at startup and remained three at Stop. Stop's median increased by 10.1 ms across these trials. A later change in ab55b3e061 reduced archive reads in the periodic self-check from two to one for eligible suggestions and zero without eligible signals. On the small fixture, imports took about 16 ms. No part of this test establishes the dominant phase during a real 3.5-second Stop.

For the next-task command I ran three pairs of isolated 14,500-task fixtures at 699febe0c4 and ab55b3e061, reversing the order in pair two. All 36 calls returned T-0001. Across the three first calls per revision, median wall time fell from 1,381.1 to 1,202.9 ms and child CPU time from 1,332.4 to 1,150.1 ms. One new cold call took 2,232 ms, so individual wall times can be higher. Across the 15 subsequent calls per revision, median wall time was 216.7 and 213.3 ms. These are offline trials of the Python entry point with self-checks. The real queue and host contention still need observation.

## Planning evidence and test reliability on December 15 UTC

A read-only replay at 085c139b81 took the 51 user-sourced Sampo inbox requests in seven groups of at most eight. The enrichment step took 41.0, 103.8, 153.8, 132.9, 174.7, 31.2 and 54.5 ms. It found tracked verification candidates on 25 requests, reuse symbols on 17 and no confident suggestions on 26. The largest hint was 880 characters. No calls, approvals or closures resulted. This measures evidence coverage. An effect on model quality remains unmeasured.

The isolated full test run from 03:02 to 05:42 UTC was pinned to 3b1155af41. Two workers ran 30,758 tests in 9,604.0 seconds across 5,184 jobs and 4,807 classes. The process exited 1 with 392 failing tests and 52 errors printed in its output. The runner called 203 failed jobs “classes”. One browser class accounted for 20 separately run methods, so the number of distinct failing classes was 184 (3.83%). The 203 individual rerun IDs are still useful.

The 444 failure and error blocks include 35 rejected setup commands naming tests/test_calc.py before any step declared it, 12 for parser.py, ten for win.txt and five for lib/adopted.py. There were also 36 assertions reporting missing or unavailable headless Chromium, five requiring Node and Playwright, eight obsolete shape stub signatures and two missing JSON import errors in the cost report. These groups are partial. The test environment excluded normal user files, network, model services and the local browser cache. An unavailable dependency in this run does not establish a failure in production. Newer revisions need a separate whole run.

## Retesting the historical failures and timing close checks

With the locally installed browser available read-only, the same 203 failed job identifiers ran 2,323 tests on b003343d58 in 1,049.5 seconds. There were 379 error or failure blocks across 157 classes. A subsequent check of 17 selected classes at 7a6dc79a8c used the normal Git system configuration and a correctly named node_modules mount. Of 343 tests in 125.4 seconds, 59 blocks in 13 classes remained. Four classes cleared in this selection, including Recorder, GitDrivers, PlanAutoFill and DomSvgBoxExtraction. Changes in both checkout and fixture prevent attributing the entire difference to the environment. In a separate Recorder comparison the forced Git override led to 31 failures, while all 44 passed without it.

For the close preflight, use the disposable repository in test_close_one_view.Base. Land NOTES.md between unrelated changes to b.py and old.py, leave MASTER.md and .fmproved present, and call the file checks with one future command true. Count calls to core.worktree_tree and use elapsed monotonic milliseconds after one warm-up. Each version reported zero gaps. These are just the file checks before running commands.

|Build|Snapshots per pass|Seven readings in ms|Median|
|---|---:|---|---:|
|c2ad8da1be|8|41.14, 40.34, 39.66, 40.45, 40.43, 41.24, 47.61|40.45|
|501447a6f6|1|8.84, 8.84, 8.71, 8.50, 8.60, 9.06, 8.69|8.71|

The median fell 31.74 ms. Separate regressions cover an unreadable tree, new edits on the next call, different starting revisions, unrelated committed notes and failure to read a patch. A hook the check never noticed and a binary Python change both produced exit zero before c2ad8da1be. Each now returns nonzero under the same always-passing command. Owner-review and production throughput figures remain unchanged during the hold.

## Stale lanes and the local integration inventory

At 871d29bc36, 16 of the original 653 local refs have been integrated. A new trial against the build found 50 changes that merge cleanly, 30 equivalent trees, 557 conflicts and zero unreadable comparisons. These classification totals can shift as the build changes. The scan took 41.99 seconds with a separate drift count for every distinct tip and 36.27 seconds with one build history walk and exact drift counts for task-bound tips. The two comparisons agreed on every task and inventory count. A third scan in 36.84 seconds distinguished later edits from reversions, moving 66 cases from rework to review. The [record by task](LANE_REVIEW.md) includes the starting thresholds and limitations. No production acceptance is inferred.

## Additional controlled comparisons • December 15 UTC

|Workload|Before|After|Scope|
|---|---:|---:|---|
|Urgent queue example|T-3 waited behind ordinary T-1|T-3 next after active T-2|One simulated queue, fastmerge.py scope|
|21-task train with sibling writes|20 done and one stale audit|21 done|A concurrent run and a repeat. Deterministic coverage includes a persistent edit and a new file.|
|Medium plan with normal review enabled|AttributeError on missing type|FIX and FEATURE both validate|Direct preflight with ordinary process scoring|
|Two changes sharing one criterion|Reached task creation before refusal|Rejected by the planner before creating a task|Scripted correction completed as M on the first task ID|
|Card selection on the same 217 probes|162 first, 170 top three|163 first, 172 top three|Old and new purpose text. Nine tools below the offer cutoff became seven.|
|Exact-body groups in the source audit|12|5|Seven equivalent pairs consolidated. Five groups with distinct inputs retained.|
|Pilot event tests|9 in 3.123 s|9 in 1.648 s|No unused worktrees. The ledger and event checks still run.|

See [test cost measurements](TEST_AUDIT.md) for the individual selectors, samples, skips and limitations. No production throughput, quality or token credit is assigned for these fixtures. A separate pre-repair selection of eight classes at d2ddd6c37a showed 32 failing or erroring methods. Several fixtures could no longer reach the behavior they were intended to test.

## Dashboard refresh comparisons • December 15 UTC

The same in-process poll in two isolated clones used 705 fixture directories, 20,000 synthetic ledger entries, an empty outer view cache and a simulated 10 ms read for each directory. At 39177cd6bb it visited all 705 during the request and took 7.7773 s. With the new slow sections prepared before the request, the poll visited zero directories and took 0.0139 s. That saved 7.7634 s of waiting in this single pair. The initial build and the cost of a worker refresh are outside the second measurement. This does not predict a cold start or the live PC's latency.

An offline plugin-kit fixture held the status command unavailable for 120 simulated seconds and counted only UI reads. Every two seconds the test advanced the clock. The cumulative counts below sample every ten seconds from zero through 120.

|Pane version|Cumulative reads|Total|
|---|---|---:|
|93443fc196|1, 1, 1, 1, 6, 11, 16, 21, 26, 31, 36, 41, 46|46|
|59aab4d306|1, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3|3|

The revised pane avoided 43 of 46 attempts, a 93.5% reduction. A permanent test in mods/sampo-ui/tests/foreman-ui.test.tsx covers the pause and successful manual recovery. The offline kit ran with empty user state and networking disabled. Neither live session resumed.

## Follow-up and restart recovery · December 15 UTC

At 59aab4d306, seven checks failed in a repeat of 36 previously affected tests (57.6 s). The seven classes were CommitScope, Bound, Planted, ConfigParity, Restart, TrunkWaits and StackedDependent. StackedDependent passed on repeat before any changes. A check reading an intended new file had no matching create step. Other fixtures assumed an unmerged close or bypassed real completion. At 1d71192a84 those seven classes plus seven integration groups passed all 86 checks (87.6 s). The new mixed proposal completed one valid follow-up and discarded five invalid ones, and the bound fixture stopped after three rounds. These overlapping selections are correctness evidence only.

## Model history cost · December 15 UTC

In a controlled 8,192-token window, send 2,048 ASCII user characters, a single write of 18,000 ASCII characters to calc.py and a seven-character result. Ask for 8,192 reply tokens. The wire JSON length divided by four was 5,081, a rough comparison and not tokenizer ground truth. With either internal or OpenAI input, the earlier conversation estimate was 513 and the output budget was 7,167. From 5b27b822eb, the estimate is 5,031 with a cap of 2,649. The 512-token margin fits. A separate three-call example with 3,000 wide characters exposed the same omission. Tests cover the bodies received by two simulated API endpoints. These are potential overflows avoided, not model success rates.

A stress request included the first 200 tracked files and 11,950 ASCII characters at context 4,000. The file list had to shrink through all four sizes. Across 21 invocations in the repair checkout, 5b27b822eb called Git 126 times at p50/p95 38.56/41.24 ms per trim. The change in 08c9461455 made 21 calls at 5.21/5.60 ms. The median fell 86.5%. Both final estimates were 2,994 tokens. Timing includes competing offline checks and excludes model time. T-13474's six selected checks passed before and after integration. They took 16.727 s and 17.330 s respectively. These checks do not establish a speedup for restart under load.

## Task budget reliability · December 15 UTC

In a temporary Sampo project, the phrase requesting one self-filed task per day matched the intended three triggers. The incoming handler wrote the same table three times. An injected failure when the second row was present left one row changed. With dd270c1420 there is one locked write and the same failure leaves zero changed rows. Invalid JSON, a list instead of a table, a read denial and a missing link target are preserved. Four missing operator notices were reproduced before 62d7878045. The new tests cover terminal automation with and without a busy state lock, an unapplied budget and a successful write followed by a lock failure, plus an unavailable ledger. These measurements use simulated prompts, no live settings.

## Queue, prompts and dashboard · December 15 UTC

The isolated historical selection ran at 1381ec9149. Of 157 previously failing classes, 56 passed and 101 failed in 1,543 tests (932.2 s, 2 workers). The tests in those classes changed since the historical baseline. This is a repeat by class, not a count of independently repaired defects. Logs contain 152 error or failure records. Coverage still excludes live services, active display capture and the reliability of unattended model-generated code.

A simulated 158 by 42 cell dashboard used one real Pillow render per emitted frame, simulated tmux, a synthetic view and a four-second virtual clock advanced by render CPU time and sleeps. The original T-14205 code drew 20 frames for each case. At f20870b8c8 an unchanged backlog drew 1 (0.9620 to 0.0673 process CPU seconds), active work drew 9 (0.9591 to 0.4514 s), and a pane missing after 0.5 s drew 2 (0.9601 to 0.0941 s). The last case exited after three consecutive misses. Virtual elapsed times were 4.07, 4.45 and 2.93 s including the final sleep. These measure work, not wall-clock frame latency in a terminal.

The shared Sampo rules shrank from 6,359 to 6,003 characters. Fixer bytes went from 4,541 to 2,750 and resolver bytes from 4,281 to 2,652, a combined reduction of 38.8%. One earlier check inferred edits to tests/helpers.py as well as app.py and tests/test_util.py when the check ran through the helper. Scope now excludes the implicit helper while permitting explicit work on it.

A temporary task folder held 1,200 planned briefs, the first 24 with disjoint trunk failure classes. With one warm read, no changes or competing writes and 11 repetitions per version, the f67e694f2f pass took 25 list reads and median/maximum 144.65/150.21 ms. At f974120299 that became one read and 6.13/6.20 ms, a 95.8% median reduction. An injected join error originally dropped the other task. It stays captured after 5e6f978630. The next-command test also went from two warm loads to one with folding forced on every command. Normal commands use a one-minute throttle.

## Pre-edit rule check · December 15 UTC

A single index checked all 318 public Python modules. With the original map reader, it reported 318 missing entries, matched zero master bullets and found 127 shard entries in 327 ms. With canonical names and linked lookup, 313 entries matched and five needed attention in 34 ms. After the ceiling link, ETA title and three missing entries were repaired, 318 matched in 42 ms. These are single-process samples of the documentation check. The complete rules command also reads the tests and checks source text.

## Builder and review recovery · December 15 UTC

The previously failing 101 groups ran 1,041 tests in 500.1 seconds at f2f7ecf384. 24 groups passed and 77 failed. That rerun used a more complete isolated environment. At least the Git author, build ref and PATH cases depended on fixture setup. The later narrower runs cover newer work and overlap these results.

At 5204b2b97c all seven initial runner cases failed. A planned worker fixture without a model produced no edit and the missing model failure returned 0. After a59a3f59e9 the worker needed no separate profile. After c9f6bdba8f a missing explicit model exited 1. The through-lane fixture then saw exit 1 on the original arithmetic check, a worker repair, one green check, a commit in the task checkout and one request to the mocked review pilot. Trunk stayed unchanged. No production credit.

The prior Codex command failed argument parsing. Local help-only probes on 0.177.4 accepted the revised worker, resume and review command forms. Three simulated reviewer turns recorded 30 uncached input, 15 cached input and 9 output tokens with unknown cost. Cut, failed, nonzero and incomplete turns produced zero audits. The overlap of these tests prevents summing the 244 builder and 294 reviewer checks as distinct coverage.

## Merge waits, hook costs and evidence · December 15 UTC

T-12471 described 13 requests waiting 45 minutes. In the reproduction a fixture held the trunk lock about 0.45 seconds against a 0.10 second automatic wait. Previously the explicit merge lost its queue marker and never merged. With QM_WAIT_S=5 the marker remained visible and the fixture merged once. Production default for manual requests rose from 120 to 3,600 seconds. No live merge was attempted.

Hook CPU time in ms, measured in an isolated checkout from the benchmark payloads with one active task and ten queued. Each sample starts a fresh process after one warmup. The table gives the median and maximum of 11 child CPU measurements and import trace line counts. Before was c406222268. After was 3be3ee58e8 plus the change committed as 5d2f27b032.

|Event|Before median / max|After median / max|Imports before → after|
|---|---:|---:|---:|
|SessionStart|94.60 / 103.56|91.98 / 95.01|189 → 189|
|Stop|88.82 / 93.05|71.13 / 78.66|201 → 176|
|MessageDisplay|28.12 / 29.71|25.51 / 27.79|79 → 74|

Stop saved 17.69 ms at the median. MessageDisplay saved 2.61 ms. SessionStart's import count stayed flat. These are small CPU samples. They do not measure end-to-end model latency. The 394-check run at ccef0f9e0d had two failing methods in Stop. The expanded 448-check run at e4973787f8 passed at two workers in 219.2 seconds.

On the inherited-failure fixture one different method and three incomplete records all received green before 90946f3f99. All four now stay red. A matching method with a complete normalized failure still passes. The proof cache writes once instead of twice and the old-proof fixture rechecks one red module once across two lookups. The green module had zero reruns. Capped results cannot excuse a class. The path-based surface proof used seven settings reads, now two including path detection. Two explicit surface steps used eight reads, now one. No live completions credited.

## Intake model selection · December 15 UTC

At 2dd2d5f213 four out of five new eligibility tests failed. A three-profile registry picked the first model despite a recorded third-place profile winning. A stricter 95% bar and a missing backend were also ignored. A real benchmark record on synthetic inputs now selects the named winner alone and rejects an answer at 90% when 95% was required. A newer winner and an earlier approval replay both failed before bf1dc3d1d1. All 225 routing and integration tests passed afterwards. A blocked discovery took 2.002 seconds against a 150 ms allowance before 2dd2d5f213. It now returns within the test ceiling of 1.5 s and makes zero late calls after release. The underlying discovery thread can outlive the caller. No live backend or model-quality measurement is implied.

The historical Smith test asked a check to read an undeclared file. Only one of three closing rounds ran. The shared fixture names each new file and checks its contents. All three follow-ups and the initial task closed in isolation.

## Inbox accounting and triage replay · December 15 UTC

The 10,938 current Sampo task files contain 1,577 captures. Of those, 749 are assigned to open batches and ten to other lanes. The remaining 818 match the generated main inbox exactly. Of these, 744 were discoveries by backlog clock, 72 user or steering requests and two urgent. Only 16 had parsed acceptance criteria, 13 had steps and zero had both. This is an intake count. No capture received completion credit.

* In a read-only replay of 14,549 current and archived briefs, the five identical-title pairs all had distinct raw requests. The old rules proposed five joins. Preserving the conflicts removed all five. Replaying that safer plan with PYTHONHASHSEED=47, three alternating before/after runs on pre-parsed briefs produced the same serialized plan hash prefix 4a04578bb56ccb3d42. Median process CPU fell from 2.0528 to 0.3256 seconds, 84.1% lower, and rule word calculations from 51,896 to 662. This isolates scoring before the later ownership filter.
* In the current brief set, 23 model items and 17 candidate lists included held batch members before the ownership filter. Both counts became zero. Six possible automatic folds above the timer score threshold had different raw requests and failed full equality. No live writes.
* Replay time was fixed to epoch 1797324600. Use the current task set from that snapshot and stub the model to return an empty array, suppress raises, forbid apply, and lift MAX_CALLS only for measuring the full input. 403 eligible tasks included 101 in 11 shared groups. At f89285410c a full pass needed 313 prompts, 372,378 characters total, maximum 7,787. At e6d676ec71 splitting ambiguous groups required 331 prompts. With indexed candidates and four decisions per batch, all 403 fit in 101 prompts, 186,369 characters total, maximum 2,940. Across three alternating trials against f89285410c median process CPU fell from 1.4087 to 0.1004 seconds. These are input preparation measurements. The real 150-call cap and 240-second time limit still apply. Provider latency, billed tokens, verdict quality and real completions cannot be inferred.
* Four plan writes caused four full view renders before 419e23b775 and one after. Three local raises went from three renders to one. A separate regression kept the model callback outside the deferred view context. Tests used synthetic tasks and isolated state.

## Saved command output and runner reasons · December 15 UTC

Use `sampo quiet find SLUG QUERY` in the project that saved the failed command, passing its exact slug. Multiword queries match an FTS5 phrase. The newest hits appear first with file and line number. Default 40 hits, selectable with `sampo quiet --tail 5 find SLUG QUERY`. A miss prints nothing and exits 1. Use `sampo quiet -- find …` to run the system command. The original keeper's two-megabyte limit per run still applies.

Twenty synthetic saved files held 100,000 lines and 4,799,121 bytes. One phrase occurred in the oldest file. Three in-process searches took 0.0959, 0.0959 and 0.0953 CPU seconds. The result was one line. No inference or production logs were used. T-10932 fixtures reproduced one serial failure mislabelled as a login or crash and two parallel failures without their specific reason. All three now record unchecked_action. The independent network error retains its reason. The actual paused provider was not exercised.

## Planning eligibility and context · December 15 UTC

* Read-only replay over 10,938 current task files. Isolate capture selection by omitting the planned queue, simulating no cooldown, user waits or live holds, and giving the picker 2,000 slots. At 3022e6e376 it offered 75 items, including 27 under live batch hosts. At 3d21391ba1 the same replay offered 48 with zero batch members. At dcaa5d5db1 it offered 64 including 16 direct steering requests. Five derived steering records stayed out. These are eligibility counts only.
* Of 1,421 visible planned or captured briefs, 74 had an inbox join in the log and one more had explicit added instructions. Among 72 receipts with matching titles, 70 raw request bodies differed. Possible formatting differences mean this is a review count, not 70 proven losses. Full contract text grew from 912,816 to 919,626 characters across the set, 0.75% for the extra evidence. A quote-heavy fixture was cut in the middle at 2,500 of 3,103 characters. It now parses with all fields present.
* The 91 retained inflow-cap log entries included 72 with different numeric tokens between filing and host. Clipped titles and dates can account for some. In the unchanged prediction cap fixture, seven numbered tasks had produced one capture. The correct first five now enter the inbox. The second tick adds zero.

## Replacing a failed check · December 15 UTC

At ae317f2a15 the CLI confirmed a successful proof, then rejected the edit with exit 2. Repeat with test_lanes.VerifyPathLint and test_core.SwapKeepsTheOldCheck. The original grep must still decide the result. Append a read-only file check. The original code lacks the required text and the fix adds it. At ab1f93804a the proved edit succeeded. Worktree runs alone, a typed pass and the inverted grep were refused. The latter now genuinely fails on its starting file before passing on the changed file. A marker in output, lost tree ID, changed base, different worktree, timeout, missing module and empty run also failed to authorize a swap. The trial changes one criterion and closes no task.

## Model evaluation and recovery drill · December 15 UTC

On 9ca9e4dce2, all five selected classes reported failures across 29 tests. Six failed commands in Kinds, Compare and KeptArmPairs ran against a restored path with a stale open file. In SmithArm two scripted scenarios returned zero closures and the planted wrong-tool call was never reached. In LanesKind the first stop of each set had no registered builder. A traced launch showed a nested model invocation writing the simulated readiness file. At 642b21fb87 all five classes passed alongside the restored-file and shared checks. Both scripted closures succeeded and the planted wrong-tool rate was 1/2. Both sets of three lanes recovered and retained their edits with zero duplicate patches. These are tests of the evaluation harness. They do not measure a model's ability to solve the held-out programming problems.

## Routing and model comparisons · December 15 UTC

* Isolated Python process, five runs per revision, 256 layers × 128 experts with hits equal to (layer + expert) modulo 31, total 128B, active 12B, four active experts, four bits and a 52 GB target. Median planning CPU fell from 143.905 ms at 4860fad32e to 42.479 ms at 6d049a9fa4 (70.5%). Peak process RSS was 49,752 and 49,828 KiB respectively. The sorted JSON result SHA-256 matched at 7530c13a5c46a339b454c838ef78985e3e5d6f6679c5cea73a576b9464a40792. Repeating with the new bounds produced the same digest.
* The comparison fixture used 20 cases. It retained 15 passes against a 16-pass baseline at a five-point margin, then stopped at 13. Reordering two named outcomes yielded zero wins and zero losses. A changed set, duplicate key or mixed format stopped the pass. A one-second timeout previously left a child that wrote a file after the deadline. Under the same test, the fixed runner left no file. These tests measure bookkeeping and process lifetime, without a model backend.

## Daily budget and provider outage · December 15 UTC

In an isolated replay read the 10,938 current Sampo briefs. Fix time to epoch 1797324600. Stub local settlement, replace raises with no-ops, fail on any task edit and point the pass state at a disposable directory. For every model call count the prompt length and raise TimeoutError immediately. On 13ace13e55 the pass tried 101 discovery batches and 40 user reviews, totalling 228,790 prompt characters. On ff45a7c9c7 it tried three user reviews, totalling 2,843 characters. All 403 discovery tasks remained undecided in both trials. Attempted calls fell by 97.9% for this outage. No tokens or money were charged. A separate one-call test formerly made three calls. The time test started a second call after expiry. Both issued one call after the fix.

## Saved review accounting and generation scoring · December 15 UTC

* In test_lanepilot_fix.BusyFixLine two saved rounds cost $0.25 each. Interrupt immediately after the first append. Build 87bb28aad3 saw $0.25, the proposed drain from 994d4f59de saw $0.75, and the fixed version saw $0.50. Two subsequent flushes left exactly rounds 1 and 2. An interleaved replay during lookup now counts the held round once instead of zero. In test_lanepilot.FlushBusyLedger one escalation plus one lens produced three rows on contention, then two after the retry fix. A malformed saved file led to acceptance after five stub lenses. The new pilot returns an exception with zero calls and retains the file.
* In test_moons_scale.Grow, injected waits of 0.25 seconds on three model failures, one budget retirement and one local retirement gave 0, 0 and 0 seconds of worker wait before the fix and 0.75, 0.25 and 0.25 afterward. These are cumulative worker waits. In test_louhi_models.GenGrowLeavesOutTheGpuWait one 16-item sample used one profile call and one paid-provider stub, then two profile calls only. Empty, unattributed and wrong-model samples used to get a success row. All three now record an error and skip judging. These experiments used isolated fixtures without live inference or spending. The two 118-test selections overlap.

## Status cache, verification time and model quality · December 15 UTC

* In 60 alternating pairs against a263f3febe, every selfaware._cache_key(p, 30) matched. The Sampo tasks directory held 10,945 files. Its archive held 3,614 files in four folders. Cache key p50/p95 fell from 4.313/5.444 to 1.088/1.350 ms. The 74.8% median improvement applies to the key only. Production task writes still flush by default. In separate isolated runs of test_report and test_self_aware.Classify and Ledger, the same 11 tests took 41.070 and 1.965 seconds before and after omitting fixture fsync.
* Replaying research/callcards/t4838-bench.jsonl, 30 historical Jarvis pairs, yielded two wins and three losses with cards, sign test p=1.0. Cards off passed 11/30 at 449,006 mean tokens and 482.1 seconds. Eight of 16 claimed closes failed hidden tests. Cards on passed 10/30 at 531,980 tokens and 418.2 seconds. Twelve of 20 claims failed. Reported tokens including misses per pass rose 30.3%, from 1,224,561 to 1,595,939. Of 48 card calls, 36 reported success. There were zero recorded card edits. Older measurements missed some changes called through aliases. The original logs have no new proof marker, so the historical count of independently verified closures is unknown.
* In six controlled invalid cases the old training path retained six journals. The new path retains none and rejects a seventh case with a missing criterion. The three card fixtures each used two grade calls and one unused findings call after introducing independent grading. The combined path needs one grade and zero findings calls. This removes a call with a 120 s timeout when the run produced text. These are invocation counts, not a measured speedup for real generation.

## Planner waste · December 15 UTC

Before the change at a7528c6db4, the Sampo state contained 10,938 task files. Of 11,299 acceptance entries, 1,380 were exact extra copies across 63 briefs. For the 3,523 captured, planned, active, verifying and blocked briefs, 1,223 of 6,263 entries (19.5%) were extra copies in 49 briefs. Of those 49, 30 had recorded fill refusals. That overlap cannot establish the source of every duplicate. T-12053 had 254 entries, 16 distinct, and 17 recorded rejections. T-7080 had 63 entries with six distinct.

In a replay, stub the model call, supply an Approach gap or an acceptance gap, and count characters sent to the model. Compare the previous and repaired planner on the same 16 planned briefs with repeats and no completed items or evidence. No model, live state change or production throughput credit.

|Simulated gap|Prompt characters before|After|Median before|After|Change in total|
|---|---:|---:|---:|---:|---:|
|Approach|376,779|64,652|12,147|3,555|−82.8%|
|Acceptance|377,723|90,280|12,206|3,860.5|−76.1%|

T-12053 fell from 95,151 to 6,251 characters for Approach and 95,210 to 10,571 for acceptance. These are input characters. Token, spend and quality deltas require a paired model run. A rejected replacement used to leak onto disk. Six repeated opportunities now stop at three calls and one escalation with the original contract preserved. A separate 12-timeout test fell from 12 calls to three. A budget refusal before launch costs zero attempts.

## Scope timeout and attribution check · December 15 UTC

A failed scope batch with a ready, an attempted and an unanswered task used to blame the ready task. Now it preserves the ready scope and reports only one success. For six rounds alternating between a batch and single calls for two unchanged tasks with in-memory counters discarded between rounds, the timeout fixture now makes four calls instead of nine (−55.6%). Both tasks escalate once after three participations. Template and budget errors before launch use zero persisted attempts.

At cd5268cf75 only two of 126 attributed, reachable branch tips still had every changed path matching the build. T-10144's page was one. It failed two existing checks and the added tier check. The repaired page has 245 commands plus six aliases. At 400 and 1,280 pixels in dark and light themes all 12 diagrams rendered, and the document width matched the viewport. This is a local check, with no credit toward live throughput.

## Task preservation and missing usage · December 15 UTC

The T-14545 replay and exact regressions are in [the hand-merge audit](POSTMERGE_1729.md). The legacy test double ran an extra full command during a record lookup. It now runs only once. Nested directories with a hard link yielded 69,632 physical bytes and 53,248 regular file bytes in the cap test. Both are now reported on their own basis.

On the same 16 planned briefs in the earlier acceptance replay, a5d9fd935a reduced the simulated acceptance request from 90,280 to 41,024 characters (median 2,256.5, maximum 5,098, T-12053 4,890). That is 89.1% below the original 377,723. The test that let two existing checks drop now preserves both. An attempted change of requirement is refused. The simulated Approach request remains 64,652 characters.

An independent filtered scan of the Sampo ledger and September and October archives found 740 reads and 3,044 injections across 216 names. The 20,000-line tail showed two reads and 40 injections. The fixed library report matched the full scan when all three source files were mounted read-only. Initial scratch index construction took 2.117 s and a second read with an empty event memo took 0.097 s. A twelve-card call used to log ten. A test now returns all 202 reads across the 200-item ledger boundary.

At 0c9803d2d5 the 50 highest-numbered S/M/L planned Sampo tasks without scope were replayed against 22,276 tracked entries. Use _plan_prompt with one head at a time, no project prefill, the standard scope system message and models.prompt_tokens. Estimated inputs before trimming ranged from 7,387 to 7,801 tokens (median 7,509.5). After trimming only the file list they ranged from 2,551 to 2,560 (median 2,557) with 252 to 307 complete paths. With a 512-token margin and at least 1,024 tokens for output, zero became 50 of 50 fitting a 4,096-token window. The estimates omit optional prefill and batch effects. They do not measure inference or solved tasks.

## Planner and delivery stress checks · December 15 UTC

One direct planning call against a fake HTTP server with a one-second Retry-After and a five-second timeout used to send three requests on HTTP 503 or six on HTTP 429. Both now send one. A normal client in the same thread still retries. An occupied local endpoint previously received all four simulated requests from single, grouped, fill and worker planning. Now it receives zero and all four back off. A disabled profile no longer uses up the task's attempts.

For an XL task, five planning rounds with the in-memory cooldown reset produced ten rejected calls before fae4046784 and three afterwards, with one escalation. Two other regressions expanded a superseded request and allowed a response with an extra brief section. Both now leave the task unexpanded. There were 24 successful historical calibrations after adding five pairs. For each repair the known parent failed only the intended assertion, the adjacent test stayed green and the fixed revision passed both. No skipped checks.

The 3d5255fe0f [two-worker repeat](PIPELINE.md#two-worker-repeat-on-december-15-utc) verified all 500 simulated tasks in 638.368 s. Zero retries, stalls, unaccounted launches or unproved closes. No model was used. The 3,977-test [hand-merge run](POSTMERGE_1729.md) had two failures. The narrower rerun passed 104 tests. Neither result replaces the live before and after table.

## Active-task recall cost · December 15 UTC

At cca2900600 a disposable project contained 3,000 briefs, with only T-3000 active. It had touched pkg/feature.py. After indexing and waiting 2.15 seconds for the folder to settle, alternate the scan and indexed active-task readers in both orders, discard one warm-up per reader and time 21 calls to recall.activation per reader with perf_counter. Both arms used the corrected path and required a 1.5× file match. The earlier path handling returned 1.0 from another working directory. Use the sample median and nearest-rank p95.

|Reader|p50 ms|p95 ms|
|---|---:|---:|
|Read all briefs|13.7203|14.3140|
|Active index|0.0383|0.0486|

This measures the cost of constructing one relevance function with a warm index, excluding model calls, search and queue wait. It gives no basis for extrapolating daily throughput or model quality. The wider 125-test selection finished in 100.3 s.

## Historical replay and proof controls · December 15 UTC

The [same 76 historical methods](HISTORICAL_REPLAY.md) rose from 35 passing at e2ba311fa6 to 51 at d688564b80. Of 17 recoveries, ten changed the test body. One previously passing method failed, also seen at f2f7ecf384. The affected-code run at d688564b80 passed 274 tests in 95.3 seconds.

At 7d09c8db90 a mixed Python, Dockerfile, TOML and documentation change returned 1/1 proven when only Python had a test. After 49e6015c92 both untested changes are reported and the result is unsuccessful. A separate Dockerfile change with a matching test advanced from 0/0 to 1/1. Five interrupted, empty or unlaunched cases were reproduced before 869d2109e8. These are proof controls, with no live delivery credit.

## Process and test status · December 15 UTC

At 11:47:51 UTC scripts/sampo_paused.py --memory found 235 suspended processes with 6,572.7 MiB of private memory and 24,147.7 MiB available on the host. At 03:46 UTC approximately 7.7 GiB had been available. Systemwide private totals from readable processes included 5,018 MiB for Python and 3,368 MiB for Claude. These overlap the paused group. Other workloads included the browser, compositor, desktop shell and conferencing software. No unrelated process was changed.

In the paired repair check, three initially accepted cases had either a failed launch, a signal exit or zero collected tests. The fix rejected all three and accepted a genuine failing test followed by a pass. The earlier permission and empty-file fixture had returned 0/0 as success. The repaired fixture detects both untested paths and proves 2/2 with a real check.

## Combined verification at cfdee889d0 · December 15 UTC

With exactly the same 76 historical selectors, the third run recorded 58 passing and 18 unsuccessful methods in 270.881 seconds. Originally 35 passed. 15 recoveries involved edits to the test body itself. See [the per-method comparison](HISTORICAL_REPLAY.md). All 374 affected-code checks passed at width two in 171.2 seconds. These results do not change the live baseline. At the review, 562 branches conflicted, 30 had no net change and 37 had a clean textual change.

## Stop latency · December 15 UTC

The historical run at cfdee889d0 recorded 162.9 and 153.3 ms p95 across the two Stop windows. A single-test reproduction got 473.1 and 150.4 ms. The budget is 150 ms in the existing two-window test. Measurements below use separate disposable installations with five initial samples and nine in the longer window, using the same speed_promises.hook_check function and no parallel test jobs.

|Code|First window p95 ms|Longer window p95 ms|Longer window CPU p95 ms|
|---|---:|---:|---:|
|e2ba311fa6|478.6|141.0|95.7|
|cfdee889d0|468.4|154.3|101.4|
|4a39121760 patch|469.5|143.3|96.8|
|4a39121760 committed|1267.9|144.3|97.5|

The two later measurements were 7.1% and 6.5% below the preceding 154.3 ms. Cold latency remains highly variable. Both longer measurements were slightly slower than the original 141.0 ms. The actual budget test passed on the patch. A separate wider run passed 129 checks in 69.8 seconds with two workers. These numbers describe hook overhead only.

## Direct hook comparison · December 15 UTC

At 9b72e18d7f an offline Rust build ran the same synthetic small-file read as Python. The first two pairs warmed up. The next 30 pairs alternated order, with fresh state on each call. Every exit, stdout, stderr and normalized event comparison matched. Only native emitted its fast marker. Timings include subprocess launch through exit. The Python p50 and nearest-rank p95 were 25.248 and 27.393 ms. Native measured 0.611 and 0.761 ms. Total time was 761.877 versus 18.572 ms. Median latency fell 97.6% for this eligible read. No shim, installation, server, model or live tasks participated. A separate full equivalence probe used the real Rust build. This is potential savings on one path. The production mix remains unmeasured.

Reproduce in a disposable, network-disabled checkout with an offline Cargo cache and two build jobs. Use test_fast_equiv.fast_bin() to compile the locked lane profile. Use the first small-file case in fastbuild.corpus after _make_root. For each invocation recreate home/state/sessions, use _probe_env, and time the two command forms from fastbuild.probe with monotonic_ns. Require status zero, equal stdout, stderr and _tree snapshots and opposite native flags before including a pair. Keep the release installation out of this trial.

At 12:19 UTC, three of three reported workers were paused. The host had 24,889.6 MiB available. The 235 suspended processes used 6,572.7 MiB of private memory. The task snapshot showed 234 active records, 132 blocked, 49 verifying, 1,531 planned, 1,577 captured, 118 deferred and 11 duplicate title groups. Activity records differ from live workers. The verification ledger had 1,303 pending and one running entry. No live task completed during this hold.

## Historical follow-up at 9b72e18d7f · December 15 UTC

The final single-environment run at d93a3309ed recorded 70 passes out of 76 in 269.201 seconds. Five installer tests stopped before their intended cases and a sixth method expected the wrong first section. In fresh checkouts of 9b72e18d7f, the 71 standard methods passed in 268.659 seconds and five ownership-sensitive tests passed in 2.312 seconds. The [per-method results](HISTORICAL_REPLAY.md) separate the environments. Twenty-one recovered test bodies changed. Zero skips in either selection. This is a historical sample, separate from the full suite and from the still unmeasured post-restart delivery rate.

## Scheduler and close eligibility · December 15 UTC

Read Sampo task headers and refs at d46a1c45db. Compare the same selection with code through 58dfd4ec7d. No builders, inference, closes or edits to task records. The 3,523 open headers include captured, active, planned, verifying and blocked entries.

|Operation|Previous|Repaired|Coverage|
|---|---:|---:|---|
|Strict lookup, 1,531 planned, cold|104.384 ms|125.471 ms|First lookup after clearing the cache|
|Strict lookup, planned, warm median|16.693 ms|1.004 ms|11 subsequent lookups, 104 to 103 matches|
|Strict lookup, all open, cold|113.294 ms|127.795 ms|One lookup per version|
|Strict lookup, all open, warm median|29.872 ms|0.958 ms|11 lookups, 251 to 250 matches|
|Landing sweep history following that lookup|123.1 ms|0.9 ms|3,274 IDs in both results|
|Recovery candidate filter, median|562.810 ms|153.605 ms|Six paired runs in alternating order|
|Git calls per recovery filter|459|111|305 to 94 revision reads, 154 to 16 ancestry calls, one added bulk read|

The strict check calls lanes._merged_among with strict=True, followed by train._trunk_merged_ids. T-12888 had an earlier direct merge a59edbb42f, a batch merge 658b5cf3a2 and later reverts eb9e615b8f and 8f53635b45. The old strict lookup selected it even though the sweep excluded it. That proves a stale selection. It does not establish a false historical completion.

For recovery, compare the old per-record serve._on_trunk plus directory checks to serve._recovery_candidates with an empty log fallback. All six pairs returned the same ordered 704 task and retained path pairs. This stage excludes resume eligibility, dependency checks and execution. Git calls fell 75.8% and median time fell 72.7%.

Separately, lane_view on open headers, filtered to runnable statuses and excluding batched briefs, exposed 704 records. The runner held 123 direct merges and four further explicit landings (T-1217, T-8610, T-10496, T-11128) for review. Two other hand merges had work beyond trunk and stayed eligible. Of the 123 direct merges, four had retained refs outside trunk. These need reconciliation before retry. This queue view and the recovery selection use different filters and happen to have the same size. Neither counts deliveries.

The combined isolated selection passed 234 tests in 150.2 seconds at width two. Production remains on hold.

## Retained branch reconciliation and measurement controls · December 15 UTC

The d46a1c45db task-header selection had four direct and two additional explicit landings with work outside trunk. At ffa03924d1 all 123 direct candidates and six further hand or batch landings passed the retained-branch check. This includes T-9204's assigned branch and its separately retained default. Eight distinct original branch refs became reachable, from 629 outstanding to 621. These are six eligibility changes and zero verified completions. The parked processes have not consumed this checkout.

A controlled model comparison stored a 40-second reference. A later session changed the answer timing to 75 seconds. The old comparison reported 75 seconds. The new comparison reported 40. With a mismatched or absent legacy model stamp the old comparison reported 40 seconds and the new one reports no time. Each test used fixtures. Separately, five reference isolation tests failed on the old writer. All six new cases including the existing writer-lock control passed after isolation. No paid model was called.

Profile input reads per digest fell from two to one at both size limits. The candidate draft admitted a conflicting project rule in both cases. The resolved merge admitted zero. With a broken list, saved-output search showed one private fixture word and now shows zero. The repaired list permits matching again with the word redacted.

At ddb1229a97 the isolated combination ran 182 tests. The private-term tree check had no real list in the fixture. It passed separately against Sampo with the configured list. At ffa03924d1 the subsequent combined selection passed 165 checks in 60.8 seconds with two workers. The 58 maintenance checks passed. The selections overlap.

## Planner selection at 6d4ffaa7ca · December 15 UTC

Compared the ddddf144f4 and repaired serve.py selectors in one Python process against the same 3,523 Sampo briefs, parsed in filename order. Of these, 2,171 were in the lane view, 704 in the ordered queue and 129 held by explicit landing history. Use standard autonomy, no previously attempted or excluded IDs, and the same Git checkout at ddddf144f4. Only the selector runs. Parsing, cache warmup, billing, model calls, work and writes are outside these timings. Alternate the order, checking the ordered output on each pair.

|Selector|Pairs|Old median ms|New median ms|Calls to _lane_gaps before and after|Selected before and after|
|---|---:|---:|---:|---:|---:|
|Two worker slots|6|847.743|11.899|411 → 0|2 → 2|
|Urgent only, one slot|6|830.031|7.722|411 → 0|0 → 0|
|All worker candidates|2|846.403|301.016|411 → 116|357 → 356|
|Eight-task group without an explicit head|6|78.560|50.215|24 → 15|8 → 8|

The all-candidate check removed only T-10830. All other ordered outputs matched. Eligibility for planning is separate from actual delivery. An isolated two-task late landing needed one model request after the fix, down from three. The test used a stubbed reply. There were no new production observations of cost, step time or completions.

## Postmerge recording and verdict replay · December 15 UTC

At be37a812bf the Sampo postmerge directory contained 2,048 records. The states were 1,303 pending, one running under the hold, 608 green, 68 inherited, 36 reverted and 32 settled. Of 1,210 distinct outstanding tasks, 1,121 had one record each, 84 had two and five had three. The first outstanding record and 873 others had already been requeued after reverts. None of 42 stored full-run rows supplied the explicit completion marker required for strict reuse. A missing marker gives no evidence about whether the old command succeeded.

|Check and scope|Before|After|
|---|---:|---:|
|Eight quick landings with 2,048 synthetic records, whole-directory scans|8|0|
|Same fixture, record writes|16|8|
|Same fixture, median ms for the eight registrations|356.783|90.638|
|Stale positive verdicts selected by the live closer in a read-only replay|10|0|
|Stale negative verdicts selected in that replay|7|0|
|Parent probes if the repeated failing class also fails on every parent, simulated|1,304|1|
|Merges settled in that failure simulation|0|0|

The registration comparison alternated old and new code for ten pairs in one disk-backed private fixture. Both used the same eight IDs, stub suite selection and disabled worker spawn. The 74.6% reduction covers registration alone. The live closer replay combined two archived ledgers and the current ledger in file order. All 1,210 outstanding tasks had a landing. For the 17 tasks with an earlier verdict, Git and the per-merge records independently matched the pending commit in its own batch. All 17 now wait. The replay evaluates the choice of evidence. A separate completion gate can still refuse the task, so the replay cannot establish a historical false completion.

The failure simulation kept the real record ordering and only the reconstructed-merge flags. It used invented IDs, a mock failing class and a disposable state directory. Before and after, there was one head probe, no individual full run and one persisted retry request in the simulation. Only the number of parent probes changed. None of the 563 current-ledger check records inspected had a missing or noninteger exit, so the malformed-result regression is preventive. The 500 verified deliveries per day objective still needs a live observation.

## What repeated commits cost · December 15 UTC

The two archived Sampo ledgers and the current file contained 1,997 pilot_fix rows for 1,027 tasks. Of those tasks, 171 had at least three rows. Sampo's fix_round_money reader returned numeric amounts for 1,256 rows totaling $34.2855. Another 741 had no reported cost, including 22 old timeout records whose 1,000 values were spending limits. These figures describe only recorded fix attempts. They are neither billing totals nor the cost of all planning, building and review.

From December 8 UTC through the hold, 505 rounds concerned 412 tasks and 22 tasks had three or more rounds. Of 422 rows with exact finding fingerprints, 12 task and finding pairs recurred and none recurred three times. There was no class field in this historical sample, so it cannot measure the newly added repeat-class stop. The [branch review](LANE_REVIEW.md#equivalent-integrations-at-e364681f87) gives two cases where Git subjects are especially misleading.

## Picker latency and retry cost · December 15 UTC

T-11431 described a slow close inside serve._next_runnable. I ran 12 alternating pairs in a disposable Sampo project with one landed task and one independent, runnable task. A stand-in delayed the close for 250 ms on both paths. The timer stopped when the picker returned the independent task. In all 12 new runs the worker was still active at that point. I waited for it between samples. This comparison excludes real model calls and subprocess startup from the simulated close.

|Picker at the indicated code|Median ms|Maximum ms|
|---|---:|---:|
|ba65b6b5d0, inline|253.747|310.132|
|036651b244, monitored worker|1.946|2.479|

The 99.2% reduction describes selection under the injected delay. The work still requires verification time. In a separate missing-lesson test, the old no-draft path constructed the model writer twice in three retries. The new path made zero calls and held the unfinished task. The subsequent normal landing was able to ask for the lesson. A separate subprocess fixture shortened the monitor deadline to 0.2 seconds and confirmed that a sleeping child was stopped, its slot freed and its task left planned.

On the original 24-hour window ending December 14 at 23:30 UTC, the updated read-only report still returned 10 verified deliveries, 11 stalls and 54 readmissions in 121 sessions. The new retry_workers fields count failed child exits, timeouts among those exits, and the number of new holds. Zero such events in this old sample means there was no instrumentation yet.

## December 15 · Repeat cost of a merged-task sweep

Two isolated versions of train._land_prerun read the same six fixture briefs after a warm-up. Each brief had one command that slept 50 ms and appended a marker outside its Git checkout. Ten pairs alternated order. Each expected checkout count and marker count was asserted. Both versions used detached Git worktrees for commands they ran.

|Version|Median ms|Maximum ms|Extra commands over ten sweeps|Extra checkouts|
|---|---:|---:|---:|---:|
|055f6e3d60|195.459|277.660|60|60|
|454552af09|2.977|6.254|0|0|

The measured 98.5% reduction applies only to the repeated preparation stage with a fully proven, unchanged batch. It excludes first runs, final checks, commits and model calls. Changing the source tree or the environment reran both tasks in a separate two-task test. A newer failed run and a typed note each forced the corresponding command to run again.

A two-lane test observed the land lock held in preliminary verification and both closes before the change. When the preliminary check simulated a new edit, both workers still attempted finish. Afterward the lock was free during preliminary verification and the single eligible finish. The edited lane remained open. No production queue entries were changed.

At 454552af09 the wider isolated run passed 160 tests across 13 classes in 156.1 s with two workers. The separate reconstruction of the full suite at be37a812bf predates these changes.

## December 15 · T-14532 proof control

Five alternating pairs on an isolated 40-file test selection, with a 25 ms delay per file, a 30 s command timeout and 600 ms total hunk budget. The median wall time for the complete proof attempt went from 1,031.714 ms on 454552af09 to 310.612 ms on 98adaae73e. Both builds credited zero hunks. The earlier one overran the deadline while the new one stopped the control at its share. This is a timeout case. It does not measure a successful production close.

## December 15 · T-14313 dependency replay

Read 14,549 distinct Sampo task briefs including archives without dispatch. Among open tasks, 71 explicit links and 13 block-reason references led through a dropped task to a planned successor. The earlier start check missed all 71 explicit links. Following the recorded folds added 66 holds to the 3,641 open briefs, including 64 of the 1,389 canonical queue entries. Dependency eligibility went from 1,235 to 1,171. Other gates still apply. No new queue cycle or dangling dependency appeared. Nine in-memory passes over the open briefs took median 1.661 ms before and 2.098 ms after. No active work was interrupted or reclassified in the live queue.

## December 15 · Quick-merge verification T-14544

The Sampo ledger contained 12 fast_merge records with judged module counts. All 12 had more than 40 in the initial selection. Nine still exceeded 40 after selection narrowed. The December 4 16:21 UTC example selected 545, spent 5,263.1 s and merged zero. The largest of the six records since December 8 selected 471 and landed five in 1,847.8 s. There was no measured fast_merge completion for the specific December 14 timeout. The ticket's attribution to missing Chrome remains unconfirmed. The current workers.needs_browser lookup returns false for test_lanes.VerifyPathLint and all 24 methods ran with the focused checks.

Eight alternating pairs used a real detached candidate and base checkout, a fixed selection of 48 unittest modules and one synthetic lane. Each test appended a marker and performed a small calculation. The fixture asserted the number of test calls and the accepted lane for every run.

|Revision|Test executions per green merge|Median child CPU ms|Median elapsed ms|
|---|---:|---:|---:|
|f5ae4637b5|96|149.043|94.724|
|d11e19c6aa|48|87.093|93.594|

Child CPU fell 41.6% while elapsed time fell 1.2%. The original runs overlapped. This is a reduction in redundant work on small tests. A failed module still received a fresh base run in the inherited-failure test. An interrupted wide selection launched no follow-on probes. With a simulated 3,600 s load-scaled timeout and a 90 s test deadline, the old judge assigned 3,600 s to all three invocations. The new one gave each at most the remaining 90 s. A deliberately late green was rejected.

## December 15 · Resuming 4,609 selections

A single paired discovery replay in the same isolated Python process used the 4,609 unstarted names at be37a812bf. Warm imports preceded both measurements. At de251d8551 matching took 56.5326 seconds. With 4ff9ed6c15 it took 0.4551 seconds, a 99.2% reduction in that step. The two outputs agreed on 31,200 discovered IDs, 4,609 matched names, all 4,228 ordered classes, all 17,653 selected methods and 211 whole classes. Applicable filters per class ranged from 1 to 239 with median 8. Previously each received all 4,609. The larger runner check passed 290 tests in 97.4 seconds. This is a test-runner saving. It does not estimate deliveries per day.

An equal-size one-line addition fix with the same timestamp as the broken baseline scored 0/1 in a simulated container that inherited the host cache prefix, then 1/1 under the isolated fixture. This is evidence of one harness error. It cannot quantify the performance of an actual model. The 107-test follow-up covering builder contracts, focus locks and the SWE harness passed in 41.0 seconds. The two failures described in T-14343 did not recur there. The 80-test machine-agent and fake deployment run passed in 33.1 seconds. A separate 115-test index and supply run passed in 27.3 seconds including a concurrent cache change. Five installer methods and two worker checks that failed with remapped ownership passed in private runs retaining system file ownership and disabling Internet sockets.

## December 15 · Outbound inventory cost

Three assertions did three complete library parses and audits on each run. The isolated two-worker HTTP and inventory run at 3e296da861's code took 64.5 seconds for 48 tests, including 56 seconds for the inventory. With fa460820c0 it took 27.8 seconds for 49 tests, including 19 seconds for the inventory. This single pair saved 36.7 seconds overall (56.9%). The added regression ran the class twice in one process and counted one scan for each invocation. The original code counted three on the first invocation.

## December 15 · Recovery of the ten failing classes

At fa460820c0, the two-worker runner passed 349 tests in 20 classes in 104.9 seconds. That includes the failing classes in test_bench_swe, test_factory_targets, test_builder, test_supply_delta, test_guard_writer_index, test_guard and test_outward_sink_inventory. The five failed Installer methods and two failed methods across BuiltinTrust and RoundFour passed separately in 5.788 seconds with original system file ownership, Internet sockets disabled and a private copy of the checkout. The ordinary ownership run covered only the seven previously failing methods. No combining these results into a whole-suite pass.

## December 15 · Batch proof and lock contention

Read-only replay on the Sampo task folder found 10,938 current records including 114 dropped user records. Ten auto-joined requests went from hidden to visible. Their hosts comprise four planned, four active, one captured and one done without member proof. Nine still appeared in the host's batch membership. The oldest request was 37 days old. Including archives yielded the same ten from 14,549 records including 237 dropped user records. This adds a median 16.217 ms cold and 10.630 ms warm to scan prebuilt current metadata in nine samples each after warmup. With archives the extra cost was 24.579 and 18.070 ms respectively. The current-directory next view could differ from the scorecard when an unresolved join exists only in archives. No host or request was changed.

Two formerly accepted incomplete batch proofs were rejected. 102 proof checks passed in 55.5 s and 122 queue and scorecard tests passed in 32.7 s. The contention replay formerly converted one gate refusal to a charge and omitted a deferred wait write. Both now keep their verdicts, with zero extra charges in 41 tests taking 25.983 s. At sustained contention the pilot made three attempts instead of six, cutting scheduled retry sleep from 90 to 45 seconds plus time in the locks. Interrupted escalation stopped at the third charge. The wider 90 tests passed in 61.9 s. In a separate three-lane restart a busy middle task previously aborted the scan. Now both neighbors queue, the middle remains held and no task is charged before launch. The 92 scheduler tests passed in 43.2 seconds. These are fault injections, with no live backlog completions credited.

## December 15 · Local model evidence and status latency

T-14527 replayed calls.jsonl and its rotated predecessor at the last recorded call, December 14 at 23:56:02 UTC. A separate parse counted 79 calls within the prior hour, including 17 loopback. The new status line agreed and showed zero for the paused hour. Destinations and command origins are two breakdowns of the same traffic. Remote profile calls may incur charges.

The initial implementation spent 428.570 ms reading the cold report in a read-only replay. In the paired follow-up, clearing process caches and using the same log snapshot gave a nine-sample repeat median of 322.638 ms before and 6.442 ms after a 442-byte disposable checkpoint, down 98.0%. First samples were 345.321 and 312.952 ms. This measures the report function with the project already resolved. In an already warm process the earlier reader also took only about 6.5 ms. A separate equal-size ledger correction left a stale HIGH escalation count of one before the fix and zero after. Status and review checks passed in groups of 84 and 96.

All 102 historical shadow rows had a model family and zero reported tokens with reason no commit. The reference passed 86 times, including 59 fixes and ten features. The 102 rows took 4,585.2 recorded seconds combined. They support zero measured agreements and no rate. Until now the watcher still graded the reference. Five empty child outcomes in fixtures now make zero review, overlap or test calls. A torn trailer retained the earlier 15 reported tokens. 120 tests passed in 21.7 seconds.

An isolated Sampo home reproduced a missing guard result. The actual replay wrote a single event in the temporary ledger for 131 labelled cases with zero drifted and zero broken. The existing gate accepted the new result. Missing seed data, failed validation and less than one second remaining all prevented model launch. 132 tests passed in 30.2 seconds, with the Seed class taking 11 seconds. The production launch count remains zero during maintenance.

## December 15 · Shadow starting code

A real Git fixture with a scripted builder reproduced the old starting file containing the reference answer. The corrected run got the broken starting file. Its new commit and the original reference passed the identical test restored from the reference, file overlap was one of two and the original checkout stayed clean. No candidate commit, a tip on trunk and an unrelated recorded fork cannot supply a passing candidate. The later stacked parent is excluded. All 133 applicable tests passed in 32.7 seconds. A future real comparison still needs reported inference, an eligible task and approved budget.

## December 15 · Separate sandboxed test runs

The original grade launched an ordinary command even with no isolation available. The fixture reproduced it and now fails closed. A real nested job sandbox distinguished exit 0 from a test failure, and a missing namespace or timeout supplied no comparison. The 142 checks passed in 29.1 seconds. A subsequent file contamination fixture failed in the shared directory. The builder left an untracked file and the first test generated a new file. With separate checkouts both grades passed against the same tests and the worktree inventory returned to its original single entry. The 142 checks took 39.5 seconds under concurrent load, including 20 seconds in the guard fixture. Neither duration estimates live throughput.

## December 15 · Check repair accounting and run history

On the fake model integration test, one planner-corrected check previously left plan_edits absent. It now counts once with one repaired plan event. A refused proposal still contributes zero. All 38 tests passed in 52.1 seconds. A second fixture accepted outdated repairs after a base change, an edited command, task closure or different criterion text. The corrected path refused all four. A killed run after a journal intent formerly loaded the proposed check even though the task still had the original. It now loads the saved command and preserves the one-attempt limit. A separately replaced command stops the resume. The 51 checks passed in 59.8 seconds.

A malformed first JSON line formerly hid the entire run and a textual timestamp broke sorting. Both views now render, and replay identifies all four bad rows in the mixed fixture. The 13 view and event checks passed in 17.5 seconds.

## December 15 · Restart file selection

In a fixture with 12 newer display logs totaling 2,506,752 bytes and a single pending execution journal, the median of nine runs after two warmups was 17.804 ms before and 0.020 ms after. The reader formerly chose T-0002 from a synthetic display file that looked like a journal. It now chooses T-0001 from the actual execution file, never opens the display file or its symlink, and preserves an asked-once record after four bad lines. The 26 restart and history tests passed in 25.4 seconds. The timing excludes model calls and worker startup.

## December 15 · Lane listing and recovery

With synthetic Git output at the observed scale of 10,938 briefs and 885 secondary registrations, assign every eleventh brief to a path modulo 885. Assert all 995 members are returned. After one warmup, measure seven calls to lanes.listing at 54695f5d98 and eb71b795fc. Metadata reads fell from 9,680,130 to 10,938, median matching time from 219.598 to 4.682 ms (97.9%) and maximum from 224.618 to 4.818 ms. Git and rendering costs are excluded. A one-shot iterator used to lose both members of a later path. Nine checks passed in 21.0 s.

T-14398 reproduced eight inspection failures and seven targeting failures, including returning T-0002 for T-0001 inside a neighboring checkout. The two runs passed 45 and 58 checks in 30.1 and 30.5 s. These counts overlap.

T-14390 reproduced two stale reviews after a rename and one after a failed path read. Each returned timestamp 2000 instead of 4000. All 20 checks passed in 24.0 s. Both assume-unchanged and skip-worktree hid a changed tracked file. An unreadable index was also accepted. All 24 acceptance checks passed in 27.8 s after correcting one test assertion to allow Git's quotes around a spaced path.

Five recovery races failed before d34c607201. The new cases cover reopening, reopening then closing again, a changed binding, a moved branch and a rewritten brief during setup. All 33 checks passed in 29.9 s. An additional cleanup fixture reproduced deletion of a moved branch, a reopened task's branch and a branch whose work had left trunk. All 24 checks passed in 33.6 s, including preservation after squash and while checked out elsewhere. All branch operations used disposable repositories. No production recovery or task closure ran.

## December 15 · Hook and review costs

The T-14381 fixture observed zero waiters after two seconds for a detached child. One background waiter now starts. The 97 launch and recovery checks passed in 55.3 s. The subject cache also raised KeyError on immediate eviction and attributed new work to an old tip. A failed subject read offered the fixture for cleanup. A failed parent walk offered it for closure. Both reads now hold the task open, and the following sweep retries cleanly. All 71 checks passed in 144.2 s.

For T-14327, use the 14,500-task hook setup described above, one profile call then 12 separate UserPromptSubmit processes. Before the change, a profile counted 1,521 calls to brief_summary for one prompt. A parity fixture now renders just one active or stranded task. It compares the terminal title with the full view including a batch member, blocked work, a cycle and a standing goal. A no-goal prompt also skips sampo.mandate.

|Median / p95 ms|Before|After|
|---|---:|---:|
|First pair, wall|251.37 / 290.84|211.89 / 257.83|
|First pair, CPU|219.99 / 264.48|194.08 / 241.90|
|Reverse pair, wall|237.61 / 295.61|210.28 / 261.55|
|Reverse pair, CPU|214.73 / 272.41|192.04 / 237.44|

The first pair started at be4732f6dc and tested the short view alone. The reverse pair measured the final change against cb6bf592d5. The median fell 11.5% and p95 11.5% in the second pair. The 155 hook tests passed in 97.6 s.

The [T-13521 port](LANE_REVIEW.md#two-commits-from-t-13521) exercised two model roles with scripted responses. Three identical refusals previously spent three strong rounds. The new path spends one. Changing the UI calls each role once. Reusing the last refusal still asks for a decision. These fixtures measure calls and accounting only. They cannot establish a live price, model quality or delivery rate.

## December 15 · Transcript costs and cold verification

The Codex reader decoded the same session header twice and allocated every normalized record before yielding. Generate a private rollout with 10,000 outputs of 2,048 characters and one usage row per ten outputs. After one warmup take three sample medians and separately measure peak Python allocations with tracemalloc. The 21,648,119-byte file yielded 11,000 records both times. From 5bca80eb8f to a95602da60 first record time fell from 43.053 to 0.057 ms, the full scan from 45.378 to 31.690 ms and peak heap from 27,983.9 to 167.1 KiB. The 53 tests passed in 36.7 s.

Add a shell call before each group of ten outputs. Of five warm samples the usage filter median fell from 77.324 to 35.284 ms and the tool filter median from 76.645 to 35.696 ms. Both selected 1,000 records. A separate fixture caught two false matches on output containing the exact field names. The 34 tests passed in 11.4 s.

A numerical replay of the first 7,132 complete meter events in this Sampo maintenance session found 51 unchanged snapshots. Every increase after the first matched the per-call total. Summing the provider's individual totals gave 989,507,667. The old Sampo reader summed the component fields to 988,718,556. After b16033d7e7, 7,081 usage events gave 7,762,440 new input, 976,378,913 cached input and 1,790,011 output tokens. The sum of 985,931,364 matches the cumulative counter. The Sampo overcount was 2,787,192. This measures one maintenance session. No charge or production token rate can be inferred. The 68 focused tests passed in 36.2 s.

Benchmark records quoted a compaction marker, named another session, or were malformed. One true compaction was reported as six. A non-object question record also raised AttributeError. Session filtering and decoding fixed both. The 61 checks passed in 117.3 s.

With an empty timing file, two CPU slots and run.py --estimate -j 2, the whole suite estimate went from zero work to 20,728 worker seconds for 5,182 declarations. Declarations include some helpers. Direct execution uses the actual remaining classes. The historical 4,807-class run needed 9,604 seconds. On that input the new two-worker estimate allows 14,421 seconds. The previous 3,840-second default was too short. This changes the available time, with no claim about runtime saved. The 62 checks passed in 36.6 s.

## December 15 · Results of the resumed run and inbox review

At be37a812bf, the 4,609 unstarted selections completed in 6,832.9 seconds on two workers, using 12,594.4 CPU seconds. All 4,228 classes in the progress counter finished. The runner reported 17,640 tests, 49 failure or error blocks and 29 failing classes. Discovery had selected 17,653 methods. The 13-method difference remains uncredited. Keep the 13,453 tests from the earlier deadline attempt separate. This is a diagnostic reconstruction.

At d900722187 the failing selections ran 191 tests in 188.0 seconds. Four classes passed on rerun and 25 failed. At cc4e82393f a focused selection covering 12 of those failures passed 109 checks in 62.3 seconds with 93.3 CPU seconds. It included five tests of model truncation. The local wrapper class dropped from 80 to 2 seconds by actually reaching the stub child. This fixes a test delay. The two medium Smith scenarios demonstrated a real distinction between a passing criterion and a test that fails when the change is undone. The version check must be linked too.

Run python3 scripts/sampo_flow.py --inbox from the Sampo checkout. On the frozen inbox at d900722187, all 818 unique visible IDs resolved to one captured brief each. Just 16 contained acceptance entries and 13 contained steps. The review follows the first-parent build history since ea47928c4a. It recognizes explicit leading report labels with a check column and a unique revision prefix, or primary subject labels. It excludes merge and revert subjects and standard explicit revert targets. It cannot infer semantic reverts, old alternative implementations or whether a test actually covers the original request.

|Source|Report lead|Subject only|Unmatched|
|---|---:|---:|---:|
|User|12|8|31|
|Steering|0|0|21|
|Discovered|11|5|598|
|Follow-up|2|0|107|
|Other|0|0|23|
|Total|25|13|780|

All 818 remain captured. The 52 unmatched user and steering IDs receive priority for review. None of the 38 matched IDs earns a completion from this census.

At 65430ef21c, three further classes passed nine checks in 39.5 seconds. The original synthetic Git name and account were the common word fixture. The public page contained that word, and shot records include a field of that name. A private checkout with distinct synthetic Git and account names passed both public artifact tests, including rejection of private test inputs. The hook budget passed in the same run. Two prior default p95s were 150.6 and 162.5 ms against a 150 ms limit. Treat this as variable timing.

## December 15 · Review spend, stall signals and isolated close

With original system file ownership at 81d8e37310, nine methods from CheckedFile, RoundTwo and RoundThree passed in 2.598 s. The disposable checkout had no Internet sockets and no access to its parent. The more restrictive whole-suite environment presents different owners. The 29-class resumed failure list now has targeted follow-up for 24 classes, including the two below. Five remain unresolved. The fragments do not establish a complete pass.

The design reviewer charged both stages to design-critic. Both charge calls lacked the project, task and role. Neither could inform budget.estimate for design_precritic or design_critic. At f5024b8569 a scripted run recorded $0.06 and $0.32. Each subsequent estimate agreed with the matching row. Repeating the same inputs left the launch count at two. The 43-test class passed in 30.37 seconds.

The launch inventory previously split each full source file again for each function in it. Extract source only for relevant definitions. A four-test run took 34.190 seconds, followed by the same tests plus the extraction regression in 5.972 seconds. The full ClaudeGate class passed 12 tests in 13.924 seconds. Its earlier failing run took about 71 seconds.

The [T-5015 branch replay](LANE_REVIEW.md#stall-report-and-t-14316) restored a read-only view. Run sampo steward stall --top 20 --json. On the paused ledger, seven timed pairs after one warmup took a median 24.371 ms before status filtering and 29.524 ms after. The raw list contained 202 tasks and one session. The 157 exclusions consisted of 46 parked, 69 planned, 27 captured, ten blocked, three dropped and two done. The remaining 46 were 40 active, four verifying, one live session marker and one task with unknown status. None is confirmed stalled during a deliberate hold.

The new same-tree worker test and existing close test both failed before 9937ae49a2. Git could not snapshot the working files in the job. After correction the isolated and host trees agreed before a change, after adding a file, and with real settings present. All 46 checks across seven classes passed in 11.8 s.

## December 15 · Landing replay for T-13183

From the Sampo checkout, run

    python3 -B scripts/sampo_pipeline.py --start 2026-12-12T06:00:00Z --end 2026-12-13T06:00:00Z --land-stops

Use the December 12 civil day in Chicago. The local clock in land.log has no date. Count only primary stop messages, omitting four later summaries. Join to a unique preceding lane_train_shape_unrun event within 30 seconds. The ledger also has lane_train_dependents and lane_train_step. Use the most recent dependent selection as the start of a group. Reject groups with more than one batch. Each step's wait is part of its elapsed time. Missing stage measurements stay absent.

|Log line|Local stop|Ledger lag s|Lanes|Dependency s|Batch s|Batch wait s|Extras s|Extras wait s|Decision|
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
|55858|09:38:14|1|1|38.12|1778.46|7.80|—|—|batch cut|
|56016|10:30:16|2|3|111.34|1786.26|25.80|—|—|batch cut|
|56181|12:11:08|24|4|142.27|2920.67|869.00|882.39|808.30|base missing|
|56289|13:09:25|1|10|93.28|1773.93|6.50|—|—|batch cut|

All four decisions were refused by the current scheduler at ba5e538119. The replay reproduces refusal from recorded evidence. It does not simulate worker scheduling or prove causation. The base at 3840f9d75 could have run out of time or failed to build. No separate base duration is available. The three explicit batch cuts spent 40.1 s waiting across 5,338.65 batch seconds (0.75%). The missing-base attempt spent 1,677.3 s waiting across 3,803.06 seconds of batch and extras (44.1%). The recorded batch step can contain more than one check. Its elapsed time need not equal the limit for one run.

The T-13430 tip 42e79425d9 is already in the build. In an isolated checkout at ba5e538119 the two T-13717 no-audit and stale-audit methods passed in test_lane_land.HandCloseSelf. The combined run with test_serve.PlanWorkers and test_serve.EscalateSameModel passed 26 tests in 43.6 seconds. T-12809 used a fake model. The planner sent three different prompts and withheld attempt four. No real endpoint was queried. The whole-suite run at 68d0c1bbfb predates this replay change.

## December 15 · Kept work and recovery leads

Of 1,089 Sampo briefs with run_kept, 382 had a missing or different lane field. Among 601 active or planned tasks whose retained paths existed, 3 failed assignment checks and 3 named live workers. The other 595 still require the normal checks. This tally reads only the Sampo task files and process stamps. No claim was made. In the detached-worker regression, both live and unknown process stamps used to enter the recovery queue. Both now stay out, a dead worker can resume and an intervening claim blocks dispatch. The stale-path regression retained the old checkout without stamping a return on its replacement. The final selection passed 118 tests in 95.1 s after two rejected drafts.

T-14252 cites T-3781 and T-5695. The task logs show the HEAD and base refusal on December 2 at 17:24:51 UTC and December 5 at 21:59:55 for T-3781 and December 7 at 00:49:50 for T-5695. Both eventually landed in 6928e106f4 and 868bee6ca3. In the disposable Git fixture both commands formerly pointed a kept lane to a fresh brief. The revised text identified queue recovery or the sync preview. Sync preserved the original commit and left the block in place. After an explicit unblock the queue selected the lane and start cleared its refusal. The two scenarios passed within 105 checks.

For T-12330 and T-14341 the short deadline completed PlanAnswerNoKeyError and interrupted PlanForm. Repeating at 6328a850a6 with an explicit 420 s limit passed all 29 tests in 111.2 s. PlanForm took 104 s. No planner script or assertion changed. For T-14381 the closes-only child previously had zero background waiters. One now waits off the picker thread. All 21 close-pass and scheduler checks passed.

The revised inbox interval starts after 244425adf7, the parent of the first system map. At the previous checkpoint the longer interval alone changes 40 leads to 44 by including T-7817, T-12809, T-14425 and T-14481. An evidence-only result is a lead for reconciliation, never a closed task.

## December 15 · Worker recovery and failure limits

The held Sampo state had 18 task execution journals excluding display logs. None contained a worker event. The following are controlled results, with no estimate of live frequency.

A scripted worker that needed the prior error and a change of approach previously exited unsuccessfully four times. With the kept queue task's evidence, it repaired the fixture on the first call and passed the harness check. A separate replay of the journal cut after that worker used to lose the completed step. It now skips that step and reaches verification. A consistently failing worker went from four launches to three, a 25% reduction for that sequence. The task remained blocked. In the final isolated run, 170 tests passed in 169.1 s, including the full repair budget for changing failures and a separate ceiling for an explicitly configured escalation model. No model inference, cost savings or production throughput was measured here.

## December 15 · Close dependency replay

The Sampo task files contained one recorded dependency wait and one release, with zero current close_waits_on fields. Three controlled races failed before d519b95b5d. Selection admitted a waiting task ahead of a ready one, the child tried to close a task given a wait after selection, and a release erased a replacement wait. All three now pass. A fourth case simulates the 250 ms picker budget being spent on the first dependency. The next pass reached the ready task. The runner, semantic failure and merged-close suites passed 104 tests in 151.3 s. These are correctness checks with no observed production rate change.

## December 15 · Local recovery comparison

Two Sampo cases, two prompt variants and two local models produced eight complete responses, zero fully correct repairs and 37/48 passing repair assertions. The failure prompt used 928 tokens to pass 18 checks. Adding a passing example used 1,039 tokens to pass 19. The four correct controls cost 784 tokens. Both pilots stopped before the remaining cases. See [the local results](LOCAL_EVAL.md#recovery-pilot--december-15-at-1715-utc) and the paired measurement log. This does not change the live task count.

## December 15 · UI routine checks

In a disposable offline home the installed mod test command on Sampo passed 273 tests across 13 files. Before the shortcut, the result took 316 lines and 30,466 bytes. The successful routine printed two lines and 47 bytes. A separate four-test mod fixture printed two passes and two failures. The old landing diagnostic dropped the name of a failing case above the log tail. The new parser returned both failed names, the failing comparison and the thrown exception. The menu acceptance command counted two entries. Two runs through a real tmux server with a stand-in for the chat host produced 1,276 × 852 PNG pairs. The second pair differed in the typed prompt region only. This validates the workflow and renderer. The installed interactive host was left stopped.

## December 15 · Measured scheduling for local shift decisions

On the same 12 synthetic shift decisions, both 4B and 9B scored 9/12 serially and 9/12 with concurrent requests. Warm inference time fell from 995.4 ms to 863.0 ms for 4B and 1,911.6 ms to 1,446.8 ms for 9B. A separate mixed trial lost the first model when the second loaded. See [the experiment](LOCAL_EVAL.md#shift-lead-and-parallel-inference--december-15-at-1732-utc). No production worker was started.

## December 15 · Small model evidence and inbox identity

* With a 4,096-token planning window, all 24 historical requests lost the directory object but retained instructions about it. At f2a8107776 all 24 omit those instructions when the object is absent. Median estimated input fell from 526.5 to 495 tokens, saving 31.5 per request. All implementation paths remained visible in 19/24 and both implementation and test in 8/22 cases with existing tests. A larger list was tried and rolled back. [Measured local inference](LOCAL_EVAL.md#file-selection) cost more and selected fewer correct paths.
* A noisy verification fixture ran one red and one green check. Before 942a9ef2d2 the worker saw only the footer and progress. Afterward both the event and the next model input contained the failing arithmetic test and the actual minus one against expected five. The [one-correction trials](LOCAL_EVAL.md#one-correction-from-public-checks) were incomplete. There is no measured improvement in model repair rate.
* Of 1,949 open briefs ending in an ellipsis, 14 groups had the same title. In 13 groups covering 26 records the first raw lines differed. These are possible collisions. Two isolated reproductions lost the second filing when the differing filename fell beyond the cutoff. A third reproduced the same issue under a 70-character rule comparison. At 3c04e238a4 all kept both distinct filings and matched a true repeat. No existing record was consolidated or closed.

## December 15 · Speed and coverage of local planner inputs

At 389762a273, pairing a test with a source after a 30,000-character word took 2.187 seconds in an isolated regression test. A separate eleven-run median on the same input at ac7e72385d was 0.367 ms. On a 22,297-path Sampo listing with 17,770 record paths, median initial ranking fell from 38.204 to 9.278 ms. Total time to replay 760 stored contracts fell from 33.139 to 11.008 seconds. The SHA-256 of the ordered baseline and adaptive lists together was 31a5a1233db2dd5af9d5fc58d783a21ecc87e3c93576922af1066382eb9c736f both before and after ac7e72385d and edc4983f4a.

The separate b9496250f2 change affects only a local directory listing too large for its allotted space. Use scripts/sampo_pipeline.py --retrieval from 2026-11-23T00:00:00Z through 2026-12-14T23:30:00Z on the Sampo state. This uses the earlier 152/608 split with a newer tracked tree, 1,858 edit pairs in the larger set, the current contract, the direct system message and a 4,096-token context. No optional feedback or repository prefill was supplied. The larger set was consulted during design. It is retrospective, with possible post-edit evidence in briefs.

|Cases|Edits visible before and after|All edits visible before and after|Extra filenames|Extra estimated input|
|---:|---:|---:|---:|---:|
|152|297 → 332|75 → 88|75|586|
|608|1,136 → 1,339|267 → 325|431|3,340|

The replay checked all previous literal prefixes and a 1,024-token answer budget. The larger set gained 58 complete edit sets at an average of 5.49 additional estimated input tokens per request. The full uncut lists would cover 472 of 608. A separate [named-test experiment](LOCAL_EVAL.md#recover-a-named-test) measured actual choices.

## December 15 · Measured source suggestions and fixture isolation

* Among the 15 historical adjacent tests without a same-name implementation, the static suggestions contained every changed implementation file in 13 cases, with one exact set. On this host the 15 initial reads and parses had median 15.85 ms and maximum 73.38 ms. Repeated in-process lookups had median 0.0035 ms. See the [paired trials](LOCAL_EVAL.md#source-suggestions-from-named-tests). Across both models the number of joint hits rose from 7 to 19. This excludes no failed reply on a case with an existing target test. Additional files remain a risk.
* A catalogue fixture attempted to open the probe module for writing under the installed package and failed with errno 30 in a read-only checkout. Fifty checks passed after moving it into the fixture. When the registry, spend catalogue and layers suites ran in one interpreter at 714930a9d4, four of 122 checks read a real project adapter against a fake project name. At 35c29d5ec3 all 123 including the new regression passed together in 9.796 seconds and in separate runner jobs in 14.4 seconds.

## Settings and batch safety on December 15 UTC

Offline disposable checks against the changed tree, two test jobs. The cumulative settings selections grew from 153 passing in 12.7 s, to 183 in 14.2 s, 214 in 18.4 s and 218 in 14.4 s. These runs overlap. Adding budget and train spend checks gave 277 in 29.3 s and then 278 in 27.3 s. The original code permitted an unrecorded 60% to 80% weekly limit increase. The repaired path refused it without a reason, recorded it with a reason and still allowed a 95% to 80% reduction. A separate batch fixture previously tried to stop the process named in success, failure and timeout output. The new code made zero such calls. All 70 selected checks passed in 12.5 s. No real configurations, processes, queue entries or managed projects were changed by these tests. These results add no production completions.

## Local configuration command

A blocked settings lock now times out after five seconds per lock. The lock change passed 222 isolated checks in 15.7 seconds. Initial CLI tests reproduced false success on an invalid native cap and a missing warning for a protected preset. With the fixes, 316 overlapping settings, parser, command, wiring and budget cases passed in 46.1 seconds on two test slots. No production setting was applied.

## Planner writes and paired local comparisons

In the old planner, changing the contract or assigning a batch before the writer ran could attach stale criteria in two scenarios. A third change after the write inherited a stale file list. All three are rejected in the isolated replay. An existing scope and a new scope both retained valid criteria. The 185 related tests took 60.0 seconds at two jobs. No live planner ran.

See [file selection](LOCAL_EVAL.md#file-selection-on-an-already-planned-task) for the rejected shortcut and [complete plans](LOCAL_EVAL.md#complete-plans-with-a-valid-json-example) for the paired local 4B and 9B results. Across 26 complete plans per arm, 12 versus 26 parsed, 0 versus 13 met the measured structural requirements, 0 versus 5 combined structure with required files. Planning tokens fell 30,951 → 27,384, warm call p50 4.297 → 3.242 s and p95 6.484 → 4.669 s. These are helper calls. No claim about the rate or cost of verified tasks follows from these results.

## Worker context and grading

On December 15 UTC, each of four correct reference functions ran six times, with the same five public probes each time. Starting five subprocesses per draft took 73.82 ms median and 74.88 ms nearest-rank p95. Starting one took 14.49 and 15.19 ms respectively, 80.4% less at the median. The four broken sources gave the same per-probe outcomes as separate subprocesses. New negative checks cover an exception compared with null and a nested boolean compared with a number. [The model runs](LOCAL_EVAL.md#helper-contracts-and-accounting-december-15-utc) include interrupted trials.

In test_code_worker.Worker the missing-test case failed with AttributeError at profile.get. The selected worker now completes step:1 and test:1, the new independent check passes and the lane stays open for review. In test_lanes.LocalBuilderTimeRun a stable failure now blocks after three results. When discovery changes between attempts the first ordinary fix remains available. In test_code_skills.Listing a broken source or plugin index hid the other catalog in 2 of 2 cases. Both alternatives remain usable. A 400-token model received a 209-character fallback against an 80-character allowance. Every tested fallback from 18 to 2,000 tokens now respects that allowance. Requested zen:ui stays visible against 40 higher word-overlap descriptions at 2,048, 4,096 and 8,192 tokens in both tool modes.

## Scheduler timing on fixed clocks

In test_serve.PlanHeads five attempts at a refused budget triggered five preflights before bb345cef26 and one afterward. Both versions charged zero model attempts. In test_serve.ScopedGapRetry the pool previously slept for the entire requested 1,800 seconds and the checked sleep is now 30 seconds. This measures the requested sleep duration. Actual dispatch includes the next scheduling pass. At simulated times 10, 10 and 20 seconds with a 90-second delay, the old 100-second wakeup consumed the retry for all three. The new wakeup consumes two, leaving the third available at 110 seconds.

## December 15 · Planner contention and Factory views

At 962b604c7c a simulated occupied local planner waits 30 s to recheck capacity, down from the 1,800 s initial failure backoff (60× shorter). Repeated contention does not use task attempts. No rate or model quality change is inferred. 12 targeted and 220 related tests passed.

At c44ea59cb1 the merged Factory view passed 69 checks in 239.9 s and 49 in 56.9 s. On Chromium at 390 × 844, 87 of 144 SVG labels in the dark phone fixture fell below 9 CSS pixels before the change. None do now. The smallest grew from 8.485 to 10.414 px. The first three older screenshot files were about 32 s apart before that trial was stopped. The new capture completed 40 pages in 69.930 s. See [lane review](LANE_REVIEW.md) for scope.

## December 15 · First completed cold run after the timeout fix

At 68d0c1bbfb the two-worker offline run finished all 4,889 classes, 5,271 jobs and 31,259 reported tests in 10,324.9 s (18,188.9 s CPU). Start at 16:27 UTC, end at 19:20. The earlier be37a812bf run cut off after 13,453 tests at 3,840 s. The revised deadline allowed completion. It did not make tests run faster. The checkout was a disposable single-branch clone with no remote, private home, new cache, installed plugin commands, simulated browsers, network and background processing disabled, remapped system owners and no rg on PATH. Command was python3 plugin/tests/run.py -j 2.

27 classes failed, with 42 distinct failing methods. Counting each subtest assertion would count one installer method three times. Of these 42 methods, 25 also failed across the earlier cutoff and resumed selections and 17 were new to this comparison. This snapshot precedes later planner, code evaluation and dashboard changes.

* All 16 methods in six installer and Claude command classes passed in 3.952 s on c44ea59cb1 with the original system owners visible in a separate isolated checkout.
* A 95-test rerun at c44ea59cb1 still had 11 failing classes out of 14 selected. AlreadyTrue had classified a weak grep as unrun while the test expected a failed run. The task remained planned. AlreadyTrue, Wrap and ClosePass passed on this repeat. A further nine checks with the installed rg available passed, including the hook speed budget that had seen a 167.1 ms p95 against 150 ms. Keep the first failures visible.
* At 2b6ec13095 all 151 comparison, recovery and ancestry checks passed in 35.9 s. Injecting status 128 on one direction of a base comparison had allowed a second query to admit the same comparison. A missing candidate history had also been mislabeled as a wrong base. Both now skip grading.

## December 15 · Targeted follow-up on the cold run

The Smith event field check added by 20ace5cfb7 broke eight settings tests in four classes. A new damaged-log example and the three existing Log checks all failed before 4d17147568. The seven settings modules and Smith run history then passed 143 tests in 28.1 s. With 6a285a1481 the private terms and HTTP tests passed 49 in 22.6 s. A synthetic reassigned PID kept an old session alive before b12eafeee9. The 33 stall and process checks passed in 15.9 s.

The prompt and lock tests passed 61 in 63.2 s, hunk proof and inherited failure tests 38 in 34.6 s, and relationship tests 28 in 42.1 s. Two orders that depended on execution timing now have deterministic checks. A tie among user captures and a one-second gap have different correct outcomes. Parallel closures can start in either order within a dispatched batch. The landing selection passed 84 in 145.3 s. No production ordering rule changed.

Before 6ba124eca5 a builder brief could be copied without proof that Git ignored its destination. The 15 path tests passed in 22.0 s after the fix, including a tracked fallback. On 1,343 detected write sites, the strict inventory originally left 245 functions with an uncertain destination. Four unreviewed writes also matched the repository heuristic. After the review 225 functions remain uncertain, at the existing upper limit. The 53 inventory, terms and path tests passed in 40.6 s. This is a static inventory, not proof that every destination is safe.

## December 15 · Lead decisions and batch ownership

In a read-only snapshot of 10,938 Sampo briefs, 9,331 were visible on the main lane. Restricting the dependency index to this view removed all open holds for 46 planned and 38 captured tasks. Of those, 31 planned and 36 captured tasks had neither a builder marker nor a currently open batch parent. This is potential exposure, not measured launches. In the new fixture, the old recommendation chose a waiting task over a free one in five checks. 35 tests passed after correction.

In two separate disposable processes, each ran 23 selections on 10,938 synthetic briefs, 1,500 captured, the rest done, with one concern on a completed item. After two warmups, the same item was chosen every time. Ranking calls per decision fell from four to one. Median selection time fell from 73.330 to 28.655 ms (60.9%) and p95 from 87.652 to 36.305 ms (58.6%). A separate test checks that a real concern boost gets a second unboosted order when needed. 48 tests passed.

Among the 10,938 briefs, batch suggestions could consider 77 planned and three captured tasks with existing assignments. The revised predicate chose zero. A locked manual attempt previously succeeded after reservation. 76 tests passed after the correction. Of 235 open batches with 1,496 member records, eight initially looked affected by 28 external dependency references. Excluding dropped members and applying the existing urgency policy leaves 25 references, representing 22 distinct batch and dependency pairs across seven hosts. Fourteen concern planned, six active and two blocked prerequisites. The new admission and ordering checks passed 104 tests in 72.5 s.

## December 15 · Circular waits and verification

The proposed grouping checks reproduced three regressions, including a cycle formed by two proposals together. 91 tests passed after correction. Running python3 scripts/sampo_flow.py --batches read 10,938 briefs and found 2,456 open scheduling units and 235 open batches. One circular wait connected 35 planned units. It comprised two standalone tasks and 33 hosts with 237 member entries, 232 open and five dropped. Nine hosts or their members show prior work. Seven units name registered worktrees.

An in-memory split of all 33 still found a sibling dependency between T-5278 and T-5279 in T-6791. The greedy preview keeps this pair together, separates 22 hosts and retains all 22 final checks. That leaves 2,620 simulated units, 2,167 with no known dependencies and zero cycles. Six of the proposed splits require review of existing work. This measures graph feasibility only. Other admission requirements still apply. No state was changed. Five new tests including refusal of incomplete input passed in the 103-test maintenance selection.

The cold run at 68d0c1bbfb finished all 4,889 classes, 31,259 tests in 10,324.9 seconds (18,188.9 CPU seconds). It had 27 failing classes and 42 distinct failing methods, 25 repeated from be37a812bf and 17 additional. In separate rechecks at 91e29ec53f, all 16 methods requiring original system ownership passed in 4.672 seconds. With the installed search tool, 15 of 16 additional classes passed in 88.6 seconds across 110 tests. Stop p95 reached 212.5 and 155.9 ms against 150 ms. Of the 27 classes, 21 have passing targeted evidence. The six outstanding are listed in GAPS.md. These selections do not establish a clean full run.

## December 15 · Lead timing and urgent instructions

At 9bca9dc08f the first new regression reproduced the lane import on a repeated Stop. The lane check alone left a second import in selfcheck.stuck_agent_calls. With both corrected at 18e43efd04, 100 tests passed in 48.3 s. Across old, new, new, old runs of the active-task fixture, 42 warm samples per version produced the same sequence of outputs. Median elapsed time went from 80.575 to 64.530 ms, down 19.9%. The 95th percentile went from 88.31 to 68.52 ms. This shortcut does not apply to Sampo's current project with existing postmerge records.

The separate 110-test selection still had one failure at 18e43efd04. test_speed_promises.Live saw Stop p95 of 228 and 156.7 ms. Its windows of five and nine calls each include the first call in a new project. Profiling that call found measure.machine_core_s_per_day importing board, which imports live. After f8dab5d8ed, 73 tests passed in 47.7 s including this benchmark. In an old, new, new, old comparison starting each call with the same fresh fixture, after a warmup per group, 12 calls per version produced one identical response. Median elapsed time fell 12.6% from 144.675 to 126.375 ms. Maximum elapsed fell from 156.44 to 129.31 ms. This fixture has warm Python bytecode, one focus, ten queued tasks and ten captures.

Of 23 urgent pipeline candidates lacking a builder or lane, 16 were members of open batches, two had dependencies and one had a retained worker path. These counts overlap. The old hint chose T-5068, already in a batch. Five candidates remained at 643218503c. All five negative examples failed before the correction. The regression selection passed 56 tests in 16.1 s. The checks establish eligibility for a hint, not permission to launch a worker.

For T-14459 the scratch cache first passed a two-method class. On a same-length assertion edit at the old modification time it failed the new assertion on both runs. Adding four failing methods separately at the original timestamp also failed all four twice. All 11 cache tests passed in 16.75 s. The original incident was not reproduced.

With 10,938 synthetic briefs including 1,000 queued and 818 captured, the side offer chose the same first task. The 56th queued item was urgent and lacked review. With 21 measured calls after two warmups, a direct offer took 0.690 ms at the median instead of 3.201, and a lane offer 0.954 ms instead of 3.185. Landing checks fell from 1,818 to one and two respectively. Git checks, capacity and local limits were simulated. The 101 tests at a1576bc6ea passed in 57.9 s.

## December 15 · Shared landing history and first Stop costs

At the 9bca9dc08f checkout, the old close hint matched 2,084 of 10,938 known briefs. The shared parser returned 2,054. Seventy were only in the old list and 40 only in the new. Among planned and captured tasks visible on the main lane without active batch parents or builder assignments, the counts were 145 and 102. One of those 43 exclusions had an undo. The new list covers both task commits and explicit merges. Eligibility for a close is checked separately. Replaying the complete history at that head returned 3,289 IDs including those outside the brief snapshot. The cold read took 132.843 ms, median repeated read 0.907 ms over 11 calls, and a one-commit update 4.964 ms. All matched the scheduler's parsed keys. Both regressions reproduced before correction. All 106 tests passed in 141.9 s.

On 10,938 synthetic briefs with the contract, process and final wait checks simulated, measure from drive entry until the selected task reaches the wait check. Across 31 calls after two warmups the active choice fell from 4.488 to 1.071 ms median, 5.749 to 1.141 ms p95. The first queued choice fell from 4.462 to 1.092 ms median and 6.255 to 1.245 ms p95. All choices matched. The new five-task regression observed zero dependency probes for an active task and two when the first candidate depended on another lane. It formerly measured five in both cases. 155 tests passed in 87.5 s.

Under competing tests, 109 of 110 passed at ec4eeffecc with Stop still over at 195.1 then 151.9 ms. The active fixture showed six synchronous writes on the first call. Four were rebuildable caches. In the same fresh-fixture design with 12 samples per version at aa16ecb1ad and the cache overlay, median first Stop fell from 132.920 to 102.820 ms (22.6%), maximum 174.75 to 112.99. Every reply matched. The 75 tests passed in 26.7 s, including a loss and rebuild test and a separate durability check.

## December 15 · Verifier interruptions

In the held Sampo ledger the verify queue accounts for 208 job_overrun records. There are 147 with stopped true spanning three task IDs from December 4 at 20:15:34 UTC through December 14 at 22:03:11 UTC. Among those 147, five followed a pm_done record by at most ten minutes, 15 by at most one hour and 38 by at most four hours. These nested counts do not identify the worker that produced the verdict. The recorded elapsed value measures the oldest queue item. It cannot quantify wasted worker time.

The former check used a day of backlog and no green within a day, subject to a cooldown. The correction requires a four-hour observation of unchanged progress for the current owner before stopping a worker on that basis. A queued job that also appeared in the registry still failed the new regression at 09db6dcab0. After 00537d722a, all 58 tests in the focused selection passed in 42.5 s, including active Stop timing. No live worker was signalled.

At 0877e0e91f, 109 of 110 passed in 93.2 s under competing load. Stop p95 measured 172.3 and 151.3 ms against the 150 ms limit. At 00537d722a the same 16 classes passed all 110 checks in 91.1 s with two jobs. This timing is sensitive to load. Repeat with the next complete build.

See [the local comparison](LOCAL_EVAL.md#december-15--selecting-listed-files) for exact file choices and tokens per hit. The narrower task reduced tokens by 55.4% on the two local models. Only the full planner was graded on plan quality.

## December 15 · Verifier clocks and planner visibility

In the registered verifier fixture the ledger attributed 122,400 s to a worker with 16,800 s of runtime. The queue was 30 hours old when observation began. After four hours of unchanged progress the record now reports the 34-hour backlog, 14,400 s of observed stagnation and the correct runtime. With no worker it reports only the backlog. All 53 tests passed in 9.501 s.

Using the 13 earlier import-based cases in scripts/sampo_plan_trial.py, read the adjacent regression module at the parent of each repair. Select the named test file plus the first tracked import suggestion without a model. Compare against each reference diff only after selection. At 6ce7266855 method-aware ordering raised exact matches from nine to 11, reduced extra files from three to one and increased coverage with up to two hints from 11 to 12. These are retrospective suggestions for inspection. They supply no proof.

Replay all 24 scripts/sampo_quality.py cases at their parent revisions. Use the request as the title, preserve the named adjacent regression as an acceptance criterion, build a one-task group prompt and trim it to 4,096 tokens. Compare 6ce7266855 and 1e68ec96dc. In the standard list the number missing a recommended path fell from 23 to zero. Full implementation sets in the file list rose from zero to 20 and sets also including the intended regression module from zero to 18. The adaptive list kept complete coverage of the suggested paths and covered 22 implementation sets and 19 with the intended test in both versions. Only 22 intended tests existed. Median standard list length remained 285 and median reply allowance 1,027. The prompt body already contained hints. These are file-list measurements only.

The held inbox scan at 572fb66028 counts 818 captures, 44 with a report reference, 16 by subject alone and 758 unmatched. Of 72 user and steering captures, 36 remain unmatched. T-3868 and T-6476 had references in rows listing multiple changes. T-3741 and T-3868 have earlier code at a2edb6cf7b under T-6608. The 27 targeted model selection and skill routing tests passed in 6.658 s. No live provider, session or inbox task was changed.

## December 15 · Answer leakage in intake evaluation

From 10,938 current Sampo task files, 2,425 were marked done and had nonempty request text. Before 664c244e75, the input from louhi._raw began with a recognized work label for 651 of those, matching the recorded type in 647. The task-ID split held out 858. Of those, 229 had a recognized prefix and 228 matched. In the first 200 sorted held-out IDs all 54 visible tags matched. These counts cover only the standard leading tag syntax in core._TAG_LINE. They do not estimate the increase in any particular model's score.

After untagging there were zero such leading tags and still 858 held-out and 1,567 training requests. The 131 tests passed in 129.1 seconds. The history has 76 decision, 14 retrieval and 3,556 cross-project intake result rows. This is a row count, with many rows per experiment. Their presence does not prove that a route changed. Both stale result regressions failed before 6087ee43ee and the selection then passed 44 tests in 13.801 seconds.

With preloaded current briefs and the same Sampo shadow records, 11 timed calls after two warmups reduced median benchmark preparation by 49.7% from 40.671 to 20.439 ms and maximum from 46.221 to 26.101 ms. The serialized outputs matched exactly. This excludes loading the briefs and model execution. One fixture formerly read 12 closed requests 54 times. It now reads 12. The 30 checks passed in 44.624 seconds. A separate rerun of 44 tests passed in 13.701 seconds after closing six unclosed test files.

## December 15 · Repeated tool context and command discovery

On Sampo transcripts for December 13 at 23:30 UTC to December 14 at 23:30 UTC, the estimate in cost.tool_price used 11,535 main and 27,694 subagent calls, 41,191 tool results and 417 tool categories. Estimate four characters per token, a write weight of 1.25 and read weight of 0.1. Count each later call up to compaction. Track reads on resumed sessions and count the same identified result write only once. This is an approximation of exposure, with no claim about the provider's actual cache retention or charges.

|Role and tool|Results|Estimated initial tokens|Estimated repeated tokens|Weighted share|
|---|---:|---:|---:|---:|
|Subagent sed|2,466|2,038,385|281,672,394|17.6%|
|Subagent Read|3,094|4,119,295|164,901,481|12.4%|
|Main sed|809|644,441|78,524,335|5.0%|
|All tools|41,191|17,121,045|1,534,925,894|100%|

The total estimate was 174,893,907 input-equivalent tokens. Do not add this to metered tokens. The incoming T-6153 test suite passed eight checks, then a copied-history fixture showed eight writes for four results. The fix passed 26 tests in 4.845 seconds.

On T-6582 the incoming patch passed 32 checks. Added bad-input cases reproduced ten failures. A Unicode line separator inside a string then demonstrated a line-number mismatch between the parser and splitlines. The corrected patch passed 68 tests in 34.328 seconds, including scope and dry run.

Run python3 scripts/sampo_pipeline.py --lookups --start 2026-12-13T23:30:00Z --end 2026-12-14T23:30:00Z to reproduce the discovery baseline. Direct invocations in simple shell lists count. Scripts, wrappers, heredocs and malformed commands can be missed. A transcript with at least one distinct tool call counts as one session. The earlier rough split counted 403 of 3,930 and did not account for shell quoting.

|Role|Sessions|Direct commands|Lookups|Sessions with lookups|Lookups per session|
|---|---:|---:|---:|---:|---:|
|Main|190|2,239|257|86|1.3526|
|Subagent|354|1,488|141|43|0.3983|

The revised total is 398 of 3,727, including 192 under task. The role examples occupy up to 176 bytes for the lead and 240 for a builder on this revision. The initial catalog version took 212.12 ms on a cold builder call. After a 6.78 ms module import the first card took 0.011 ms. Repeated formatting took 0.002 ms at the median of 11 calls for either role. The 261 checks passed in 75.8 seconds with two jobs. This measures formatting only. Repeat the lookup comparison for a matched live day before crediting the change with savings.

## December 15 · Historical model edits and inherited notes

[Historical repair measurements](LOCAL_EVAL.md#december-15--historical-edits) show zero test-pair passes in 16 plain and API-guided attempts. One 9B insertion passed among eight attempts with a lead specifying the exact gap. All four reference edits passed the same installer and tests. Cold control latency ranged from 1.998 to 19.189 seconds. All inference including controls, discarded scores and interrupted attempts used 23,461 reported tokens. No production tasks closed. The results are too small and too dependent on manual decomposition to set a default.

After a memory-pressure cutoff I stopped Sampo's idle Jeff service. Its cgroup accounted for 857,788,416 bytes of host memory and its process held 2,178 MiB of GPU memory. Free GPU memory rose from 8,545 to 10,728 MiB with the 4B model still resident. One model was loaded at a time.

At b2078445cd, a read-only scan of 779 open Sampo task records with lane metadata returned 27 old blocking notes, down from 28. One was byte-identical to its recorded starting revision. The second scan took 44.77 ms for the note lookup. Two new regressions failed on the prior implementation. All 25 checks passed after the fix, including changed notes, staged edits, new commits and a longer file with an identical prefix. This corrects one alert. It does not prove a task resumed.

## December 15 · CPU intake and verification cost

[Two Sampo-only comparisons](LOCAL_EVAL.md#december-15--cpu-intake) at df787474ea used 2,425 completed tasks with nonempty requests. The ID-hash comparison trained and calibrated in 1.277 seconds. Shared prediction p50/p95 was 0.1936/0.4051 ms. The high-ID split trained and calibrated in 1.325 seconds with p50/p95 of 0.1654/0.4551 ms. These timings exclude reading files and model loading on other services. Rule fallback increased both labels correct from 191 to 357 of 858 and 155 to 336 of 858 across the respective splits. No live model change.

The two-worker test run of test_intakehead, test_capclass and test_louhi_models at df787474ea took 136.7 s elapsed and 143.6 CPU s for 116 tests. At 00681b959f, 117 tests including a check against actual captured records took 31.7 s elapsed and 27.6 CPU s. Elapsed time fell 76.8%. BenchAudit went from 126 to 12 s and LouhiModels from 40 to 7 s. These are one paired measurement with the full suite competing for resources. The already running suite at ada5e5d431 cannot include this change.

Shipping and registry checks passed 135 tests in 134.9 s against disposable fixtures. One check verified that background --check did not change the test remote or spend a valid grant. Three recovery checks passed in 2.549 s. Two of the original three T-5223 project reporting probes failed because no concern hold was recorded. The expanded eight-class run passed 36 tests in 30.4 s.

## December 15 · Queue ranking and capture

The read-only Sampo snapshot contained 10,938 briefs. Of 3,641 open tasks only 198 had a compound score. The last recorded pass on the paused installation in state/projects/foreman-4a056f/rerank.json scored zero of 3,442 with a CLI timeout. This snapshot does not establish how many past timeouts occurred. On the same inputs, 186 open tasks eligible for removal by the former ranker were protected elsewhere. These comprised 60 steering tasks and 126 other filings. The new ranker preserves all 186. No dropped brief carried the ranking drop log line. No live decision was written.

At aecbdb33cb four simulated daily passes each retried a 120-task timeout. An empty response could also spend both calls on a 121-task set. At 489c76f4f6 the same simulated timeouts used 120, 24 and 12 tasks and stopped. The first empty response ended its pass. A partial pass retained 24 scores. A manual resume preserved the schedule and recovered 121 scores. At size 12 the unchanged ceiling of 48 calls covers up to 576 tasks per day, at least seven passes for 3,641 open tasks if priorities and the queue stay fixed. This is scoring capacity only.

At 21:31 UTC, scripts/sampo_paused.py --services showed both Sampo timers enabled and inactive with no next firing. Last triggers were December 12 at 21:00:05 and 08:30:13 UTC for tick and night respectively. They predate the session hold. The paused process census showed 235 stopped processes and 6,572.7 MiB of private memory. Host available memory was 20,097.7 MiB. GPU use was 825 MiB. No production restart or live throughput measurement took place.

A network-isolated disposable project used a fake Claude CLI that consumed stdin, slept 80 ms and failed. For each mode the first of eleven commands warmed the interpreter caches and the other ten measured capture wall time. All eleven calls count. Before e0508fdda5 the median was 202.3 ms with 11 immediate calls. At e0508fdda5 it was 201.35 ms normally and 111.55 ms with FOREMAN_AUTO_RANK=daily and zero calls, a 44.6% reduction. At e0b7a518f8 the same two measurements were 185.85 and 95.5 ms. No daily inference was included. This is an option, with no production speedup assumed.

In separate fresh interpreters, importing triggers then extracting two paths loaded sampo.lanes in 11 of 11 trials before e0b7a518f8 and zero afterward. Elapsed time for the first extraction after import, excluding the initial cache warmup, fell from a median of 27.773 ms to 0.169 ms. The initial extraction fell from 188.28 to 0.165 ms. The full capture cost also includes other imports, locks and writes. Do not add these savings together.

## December 15 · Builder context and return cost

At 46dfb6418f six Sampo library files contained interior separators beyond CR and LF. Comparing lanes._defs line numbers against physical source lines put 292 of 609 entries in cli.py and 604 of 999 in core.py on lines that did not contain the reported name. At 5beb13d930 those counts were both zero. A short parser fixture also reproduced a clipped reviewer excerpt. Six cases covering parser and fallback paths with LF, CRLF and CR now pass.

For each open Sampo brief use the title and step text from lanes.py. Find identifiers with an underscore that also appear in the public helper scan. Of 686 eligible tasks, sort on SHA-256 of the task ID. The initial 48 had 88 distinct task/name pairs. At 0bb741f369 the eight alphabetically earliest matching paths per task included none of them. At 041359df51 the new order included all 88. Elapsed per call at p50/p95 fell from 146.59/183.91 to 104.96/113.05 ms.

The next 96 tasks were checked after the change. The two implementations used the same 856 Python files and 4,955 names at d4ed1630e9. Coverage rose from 7 to 165 of 167 pairs. The count with at least one named helper rose from 5 to 96. Both returned 768 entries total. Their characters increased from 32,535 to 32,844. Median time fell from 136.75 to 103.14 ms and p95 from 179.02 to 108.99. This checks name availability only. It cannot establish that the chosen module is correct or a generated edit passes.

For the near-copy part of the return hook, use renamed copies of inventory, _stems and near_copies from 041359df51 as a simulated three-function addition. Compare with all 856 files from quality._py_files in sorted order on that same source. Before, normalization parsed both sides for every pair. Now each file is parsed once, the added functions once across all files and similarity is computed only for possible matches. One run took 53.3464 seconds before and 4.9700 after, down 90.7%. Both returned three matches in the same order with identical ratios. SHA-256 of the Python representation of path/match pairs began 5a5994d94eb1326c in both runs. The clock excludes the other return gates and model work.

## December 15 · Idea generation and selection

At df0f764ac1 the Sampo candidate and verdict files under research/genesis/moons were 112,285,811 and 55,986,084 bytes. There were 88,551 rows and 3,615 survivors. Of 6,751 last-stage write rejects, 4,311 cited the opening of the problem statement. Changing that opening alone and reapplying the complete rules moved 2,270 from reject to eligible on a read-only replay. These have no new grade and count for zero delivered tasks.

Read-only calls with those two sources linked into a private temporary directory gave the following elapsed seconds. All three sorted JSON SHA-256 prefixes matched the prior implementation at epoch 1797370000. One observation per operation, with the cold build before all warm timings.

|Operation|Before|Cold|Warm|Result prefix|
|---|---:|---:|---:|---|
|status|3.3370|1.1173|0.0851|1264ed99f902|
|survivors|0.5805|–|0.0656|120e52d7b556|
|pace|0.5970|–|0.0736|ab65a7734890|

The derived index took 5,908,976 bytes. A 20,000-row synthetic store followed by 100 appends required under 1% of source bytes to refresh, excluding the index itself. A full reread recovers a rotated or truncated file. A boundary sample cannot prove the integrity of the entire old prefix. Keep the inputs append-only.

For the separate locked funnel benchmark, write test_moons_store.cand(i) and event(i) with stage novelty and verdict rejected for i from 1 to 20,000, as one JSON object per line in each file. The two files total 12,440,017 bytes. Disable model discovery and run funnel with local_only true and max_calls zero under store_lock. Count rows and fate calls and read process peak RSS. Elapsed seconds for three repetitions fell from 2.5458, 2.5850, 2.4997 to 1.6716, 0.7015, 0.6490. Median fell 72.4%. Each source was read once instead of eight times. Peak RSS fell from 163,900 to 114,940 KiB across the three runs. All six results shared sorted JSON digest prefix e3bdf801fd59. This measures bookkeeping on settled records. Model work, repairs and rebuilding families add time.

The timed-fill fixture with one second left stopped after one call and zero waits. The prototype admitted five and scheduled 450 seconds of waits. Without a deadline an outage now stops after three attempts and 90 seconds of scheduled waits, down 80%. The store contention fixture previously raised KeyError on early refusal. The second case spent six calls and reported max_calls after three rounds with unwritten work. It now reports busy after two calls in one round and preserves one lost batch. The concurrent draw fixture allowed a second ID through while the first was reserved and recovered the first ID on failure. These are local checks, with no live inference, writes or closures.

## December 15 · Repeated plans and worker outcomes

Count project foreman-4a056f in spend.jsonl for local dates December 2–15, 2026. `sampo cost --by-role --days 14 --json` at the observation date includes the full period. Group task IDs within each role in time order. For rows without a task field, accept a leading task ID from detail. Count a shared plan as one debit and one participation per distinct member. Unpriced rows add no known USD. Keep estimated debits in a separate column.

|Role|Rows|Distinct tasks|Additional rows per task summed|Unpriced rows|Recorded USD|
|---|---:|---:|---:|---:|---:|
|Planner|4,816|451|4,365|4|546.1053|
|Builder|121|91|30|68|12.1325|
|Review|21|20|1|0|0.0859|

No separate landing or chores spend rows occurred. All outcomes above are unknown in this source. This is a selected feature breakdown, with no claim of complete billing or comparable coverage across roles. The planner rows on December 9 and 10 alone total 4,572. Across the full period, 289 tasks had more than three planning records. Rows after each task's third account for 3,642 entries and 393.2114 recorded USD. One task reached 43. The old rows do not prove the same input or error on each call. Do not treat this as avoidable spend. Recheck after the refusal counter has had a live day.

The serial fixture returned exit 1 then exit 0. Both outcomes were previously unknown. Now it shows two runs, one finished, zero unknown. The parallel fixture now reports two successful builders and two direct merges. Across five simulated landing attempts only the confirmed direct merge counted as finished. The accepted, held, empty and exceptional returns still count as attempts. An unavailable log cannot undo a real merge. Missing worker receipts must stay out of task completion metrics.

## December 15 · Spend limits and recovery

Read-only Sampo spend ledger through December 15. Compare contract.spent at 938ef244b8 with b3c2f0e81a, three passes each, median elapsed. Start at local midnight, filter by UTC timestamp and independently total matching project lines. Unknown amounts excluded.

|Start|Rows|Unpriced|Previous USD|Corrected USD and independent sum|Previous ms|Corrected ms|
|---|---:|---:|---:|---:|---:|---:|
|October 1|21,929|116|583.6010|931.0827|93.49|279.21|
|December 2|8,080|108|583.6010|590.9267|77.78|105.27|
|December 14|476|74|20.6417|20.6417|83.56|11.63|

The cap previously cut the combined ledger before project selection. In a simulated day, one $0.91 entry followed by 20,000 unpriced rows allowed another $0.20 on a $1 budget. The check now refuses that call. Peak Sampo day observed was 3,679 rows. No actual daily overspend inferred.

December 2–15 contains 121 Sampo builder records. Matching older builder names increases the builder group's recognized cost from $0 to $12.1325. Overall recorded costs stay at $590.9267. A parent-tagged fixture now exposes $0.06 to its source and the builder alias fixture counts $0.45 instead of $0.10. A $10 idea request under a $6 command cap is refused even under the higher job limit. Separate fixtures retain the judge's $0.04 return exactly once and distinguish the $0.50 timeout estimate. Dollar totals are ledger amounts, subject to routing and missing prices. No paid calls, new live completions or new live latency sample.

## December 15 · Candidate decisions and their costs

Sampo spend.jsonl had 82 fixer rows from December 2 through 15, including eight with no dollar value. None contained the new join key. The new cost comparison fixture sees one $0.15 run, duplicated in receipts, summary and transcript, plus one $0.000235 subagent. The total is $0.150235 and the lead retains only its 20 input tokens. A chain with two local calls, one rejected answer, another real call, a cache hit and a test-only call records four model steps, 40 input and 20 output tokens, $0 in API cost. These are fixture prices.

The refusal fixture records one blocked question call and zero calls reaching the user. Another session's dismissal still fails the no-questions check. Busy log writes may skip a refusal. The build race fixture at bb44548c59 awarded 1/1 and first place to a timed-out side. It now shows 0/1 with one incomplete. Two cut runs yield no leader.

The concurrent full test job at ada5e5d431 stopped before its summary. It has no passing result. The full replacement at bb44548c59 covers 4,945 test classes. It predates the race and search changes. Their selected tests are separate evidence.

### Matched Smith search replay

Feed the policy a fixed sequence of identical red candidates with an eight-slot ceiling, then use three slots with two complementary candidates and a third ineffective edit. Compare fddfc8d04c with 8de1f38516. These are scripted decisions in test_code.SearchPolicy and a disposable project in test_code.Search, with zero paid calls.

|Case|Earlier proposals / checks|Later proposals / checks|Result|
|---|---:|---:|---|
|Identical unsuccessful edits|8 / 8|3 / 1|Replan instead of applying the known failure|
|Complementary edits|3 / 3|2 / 3|2/2 pass in combination, 1/2 per original|
|No improvement|3 / 3|2 / 3|Keep the first candidate|
|More passes but a regression|3 / 3|2 / 3|Reject the combination despite 3/4 versus 2/4|

On identical edits this is 62.5% fewer proposals and 87.5% fewer copy checks. In the end-to-end calculation fixture the fake model handled the plan, two edits, a run and the separate closing look. Candidate 3 ran in a fresh copy with no third proposal call. An unusable candidate can report zero failures, so require an explicit passing outcome and both criteria. These counts measure candidate selection only. They establish no daily throughput or frontier-model comparison.

## December 15 · Small model repair and spending admission

The Sampo-only checks used isolated disposable clones, no network beyond the fake server on loopback and no model weights. These measurements do not establish a verified daily delivery rate, comparative reasoning ability or a new live token bill.

|Fixture|Earlier result|After|
|---|---|---|
|Three failed proposals before any successful action|One adjacent pair of user turns in the next request|Zero adjacent user turns. The assistant summary identifies check 1 and contains no tool calls.|
|Two identical post-work failures in small mode|With Smith at 18dcf623df the first edit displaced the correction's target. The check failed again and the script ran out in round three.|One search in fix round 2. Two candidate checks, one failed and one passed. Only the passing edit ran in the working tree, then the normal verifier passed.|
|Four short contract sections|786 estimated tokens|387 estimated tokens, down 50.8%|
|Invalid or ambiguous model receipts|18 failed assertions across seven cases|All seven cases passed|
|Unreadable limits and charge data|Seven failures and one error across three new tests|All three pass plus a historical damage test|
|Concurrent estimates|Three overspends admitted in two new tests|Zero admitted. An exact fit still launches and a crashed holder releases its capacity.|

For the contract sample, run lanes.brief_contract with T-12825, 40 lower-case a characters as the commit and /main as the checkout. Count with models.est_tokens. The (steps, covered, proof) tuples were ([1],[1],True), ([1,2],[1],False), ([1,2],[],None) and ([1,2],[1,2],True). Estimates fell from 195, 236, 159 and 196 to 90, 123, 83 and 91. This excludes the rest of the brief and the agent definition.

A read-only check of the December 1–15 local dates found 32,726 ledger entries. Of those, 22,803 had nonnegative numeric charges and 9,923 had no amount. Their recorded sum of $1,526.9172 includes historical estimates. No row was repriced. There were no entries on December 15 at this check. A malformed historical row followed a November 25 entry. It was outside this window. Unpriced usage remains a gap.

## December 15 · Pool holds and merge verification

From 2026-11-23 23:30 to 2026-12-14 23:30 UTC the two Sampo run logs had 5,157 pool records, 1,902 with holds and 1,846 with a generic “held this run” reason. Those buckets account for 274,732 appearances including repeats. No specific “held: …” buckets survived. The last nonempty sample at 22:02:20 UTC on December 14 had 13 categories. The five largest recorded counts were missing scope 221, plan gaps 172, merged waiting for hand close 122, free 90 and dependencies open 56. Full status now reads a timestamped snapshot from at most 65,536 bytes. The added reader took 0.194 ms median in 30 warm trials. The old one-line command has no extra read.

With three excluded tasks, two recorded reasons previously collapsed to generic holds. Both now survive alongside one explicit skip. In a separate three-task fixture one dependency wait now names the kept lane, two remain explicit skips, and zero become runnable.

A read-only parse of open task files at 1dd6a02608 found 3,641 across lanes. The ordered queues included 1,389 across lanes and 681 on the main lane before display filtering. The first matching explanation in a diagnostic walk of the 681 entries was

|Reason|Count|
|---|---:|
|Already merged candidates, including 123 direct retries|129|
|Open dependency|79|
|Not planned|1|
|Pending user decision|1|
|Missing scope, derivable but tier L|26|
|Missing scope, no unique derivation|185|
|Scoped but lacking plan fields|162|
|None of these reasons|98|

This walk does not grant eligibility. The 162 have overlapping issues including missing steps on 118 and missing acceptance criteria on 116. With no extra exclusions, zero of 180 unscoped S/M plans could be safely filled from tracked paths. Keep the ambiguity visible. One full state and display construction from the loaded briefs took 321.203 ms median over eight warm trials before disk writes. An isolated six-update batch fell from six queue and six inbox renders to one each, down 83.3%. The old race wrote obsolete.py over a different request. The corrected fixture skips that write and derives newer.py on the next attempt. No throughput gain is inferred for the frozen queue.

The same 21-day project ledger had 62 check_run entries. Only one passed the recorded command and exit checks, on November 26 at 18:24:48 UTC. Among the failures the Python suite recorded 40 exits of 1, 19 of 124 and two of 143. Its 176,891 seconds are a sum across overlapping processes. Doctor failed 42 times, hook benchmarks 27 and the plugin test 16. No historical run in this window offers a current reusable pass.

The T-14297 fixture trained two lanes with explicit full-check criteria on three distinct code trees. Both closes reused the train pass with zero additional checks and each reported 0.0 s for verification at 0.1 s resolution. With no pass, the separate hand-merge fixture ran one shared check for two closes while another lock acquisition succeeded. This reproduces the current behavior on small fixtures. It does not measure the earlier 271 s verification and 89 s affected phase on T-13954.

A separate regression reproduced unsafe proof reuse. An older pass followed by a missing exit code covered both linked modules during a close. Before 757c9a5429 the close ran zero of two. It now runs both. No missing exit on those 62 historical runs showed this specific sequence.

Across the 62 intervals from each check to the next or the end of the sample, 36 exceeded 2,000 ledger entries and 32 exceeded 3,000. In 51 of 62 the byte distance was under 8 MiB. These are exposure counts. They do not show how often a close happened in a gap. On the current ledger the old 2,000-entry pass and 3,000-entry failure lookups took 7.076 and 11.142 ms median, each finding zero checks. The new bounded history took 5.896 ms, finding one expired check. With a synthetic receipt followed by 4,000 actual unrelated events in a temporary file, the old readers found none in 5.465 and 8.712 ms. The new reader found it in 1.192 ms. With 1,500 entries all found it, at 3.818, 4.074 and 0.546 ms respectively. Each median uses 12 trials after warmup with the in-process ledger memo cleared. No model was called. Both the fresh success and failed-gate 4,000-event tests failed before and passed after.

## December 15 · Consolidated requests and local batch size

At 1a48af191a, 330 open Sampo briefs had the December 14 consolidation header. The main queue included 166 of them among 185 unresolved scopes, 129 among 162 scoped plans with missing fields and 25 of 26 derivable large scopes. All 1,769 member IDs had a dropped task with a reciprocal log entry. Of these older briefs 128 had acceptance criteria and 185 had explicit scope. The old short contract spent about 160 of its first 220 raw-request characters on format instructions.

Across all 330 requests, counting only the raw request field for ID visibility and every field for encoded length

|Excerpt|Member IDs visible|All members visible|Total characters|
|---|---:|---:|---:|
|Short before|331|0|91,875|
|Short f2645ce1e7|1,769|330|86,583|
|Full before|1,073|186|271,923|
|Full f2645ce1e7|1,769|330|228,359|

The character reductions are 5.8% and 16.0%. Token counts depend on the tokenizer. Including the other fields, the old short excerpt surfaced one further ID. At f7db7f6363 replaying the 166 unresolved consolidated tasks in groups of eight against 22,345 tracked names produced candidate facts for 85 instead of seven, test commands for 74 instead of seven and possible source files for 79 instead of six. Forty goal excerpts appeared on 33 requests. These are hints. None of the 78 newly covered tasks received a scope. The facts alone grew from 2,529 to 45,587 JSON characters. Preparation time per batch initially grew from 14.8 to 114.9 ms median.

For all 330 tasks the second paired measurement used two ordered lists, first the 166 then the other 164, each in groups of at most eight. Starting with empty process caches, 757f296e8a and 310c18f677 together reduced source reads from 229 to 121 and total time from 5,286.4 to 2,735.4 ms. Group p50/p95 went from 125.65/181.70 to 55.67/122.92 ms. All 249 sets of emitted facts matched byte for byte after canonical serialization. The 81 other entries remained empty.

An offline sizing replay used the 283 fillable members of the two main groups, their actual skeletons, repository facts and the current 362-character runner hint. Start each selection with up to eight consecutive entries. Intercept _fill_ask before any provider or task write. Count all prepared inputs, including those too large for a real launch. Estimated input totals use models.prompt_tokens.

|Window|Batches before → after|Tasks deferred for space|Admitted with under 512 estimated answer tokens each|Estimated input before → after|
|---|---:|---:|---:|---:|
|4,096|36 → 104|120 → 0|160 → 0|143,507 → 173,753|
|8,192|36 → 41|0 → 0|216 → 0|143,507 → 145,854|
|16,384|36 → 36|0 → 0|0 → 0|143,507 → 143,507|

Sizing all selections took an extra 7.25, 3.44 and 2.78 seconds respectively. The shortest answer allocation per member after selection was 515, 512 and 512 tokens. This avoids a predictable context failure at the expense of additional calls and a 21.1% input increase at 4K. No inferences, paid launches or actual task closes occurred in this replay.

## December 15 UTC · Ledger verification

On b718812e53 the verifier stopped after 944,894 records with a broken link at ledger.jsonl line 857749. That line consists of 12 bytes, just the prefix and two characters of the expected hash. Both characters match. The next checkpoint at 2026-12-13 18:38:08 UTC names the hash of exactly those bytes. Two existing acknowledgments at lines 928299 and 933333 name the damage. The other 940,899 live lines have no further mismatching predecessor. The historical writer and reason for the interruption remain unknown.

On the integrated branch, a read-only invocation of the verify-ledger handler in JSON mode reached 1,028,045 lines including archives, 1,006,116 chained, no gaps after chaining began, 14 recorded damage acknowledgments by affected line and one unproven link. Exit 3 keeps the distinction visible. A search across 12,990 task, post-merge and receipt records found zero independent mentions of the prior line's hash.

With injected short writes, a zero-byte return used to call write again. After c700f3a36a it raises after one call. A simulated intervening append survived the failure, up from zero of one. A quota failure after writing 12 bytes left the prior file length intact, and repeated 37-byte writes produced one complete event. No failure was injected into production.

On the frozen ledger, full scans using 8d6ca72c60 and a7e6d7417c ran in order old, new, new, old, old, new. Median elapsed time fell from 4.388 to 3.855 seconds, down 12.1%. The entire returned objects including the head and all damage details were identical. This is the cost of one complete receipt scan on this host, independent of test execution.

## December 16 UTC · Router and batch history

Across the local router log, 23,495 lines included 20,934 generation POSTs, 443 token-count requests, 2,115 GETs and three other records. Before 9695845222 the pane read zero of the router records. The generation rows included 19,715 HTTP 200 responses, 109 other statuses and 1,110 transport failures. The LAN route had 9,676 successes from 10,264 attempts with p50/p95 12.5/116.93 s. The local route had 10,039 from 10,670 with 18.7/207.3 s. These are machine-wide route observations, without task labels. Some traffic can appear in multiple logs. They cannot be added to billable usage, compared as a controlled model trial or treated as distinct delivered tasks.

On a direct replay of the log the parser found all 20,934 matching generation records. On the frozen state a recent activity read took 17.50 ms, an indexed test read took 76.14 ms with no events and a Dec 14 replay with five runs took 197.65 ms. The tests chart reads at refresh, with the usual stale marker. A 20,000-line fixture retained all 15,000 requests in the chart window and 10,000 in the five-minute rate. Reads start at 2,000 rows per source and expand to 20,000 in a burst. The byte and record caps can undercount extreme bursts or unusually long records. The top 16 links are displayed. Test history has a 256-run limit. The view stores no continuous series while the UI is closed.

The [wave 3 reconciliation](WAVE3_OUTCOMES.md) found 12 interrupted workers responsible for 1,943,379 tokens and 1,174 tool calls. Of 40 numbered lanes, 23 had no recorded start. This is a separate launch cohort and overlaps historical usage. Do not add it to daily totals.

## December 16 UTC · Shared stash races

At b0f42408d0, three of four injected backup interleaving tests failed. Two restored the unrelated text. Another lost a concurrently inserted stash while leaving the original backup. At c99064ae76 all eight interleaving and recovery tests passed. Both existing train restore tests passed too, including the named conflict backup. The combined check ran 59 tests in 49 seconds. All repositories used for this reproduction were disposable.

## December 16 UTC · Planning controls

[Local file selection](LOCAL_EVAL.md#december-16--selecting-the-implementation-by-number) reduced tokens from 27,384 to 10,095 across 26 paired calls per arm. Correct file sets rose from 7 to 12, but the number of unrelated files rose from 11 to 13. In one pass over the 13 tasks the existing method-based ranking selected 10 exact sets and two extra files without a model. These measurements are for selection only. They cannot be extrapolated to verified completions or autonomous coding quality.

## December 16 UTC · Delivered work and intake

Read-only replay of foreman-4a056f on the stopped host. Use runway.compute and backlog.report at the epoch for 2026-12-14T23:30:00Z. Look up final status in the retained briefs, including archives. All numbers depend on the available records. A missing gate or check disqualifies the row from this count. It does not establish that the underlying work is bad.

|Window ending at the baseline cutoff|Raw task_done events|Distinct closing IDs|Verified deliveries|Arriving IDs|
|---|---:|---:|---:|---:|
|24 hours|168|85|10|892|
|7 days|624|415|27|2,979|

The seven-day window had 517 strong, 103 ok and four weak close events. A strong label alone does not establish proof. The previous daily threshold for checking duplicate discoveries was ceil(624/7) = 90. The corrected value is ceil(27/7) = 4. It only affects high-confidence duplicate detection. Unrelated work and protected requests still enter. The active strict mode is identified by run.require-proof. Its alarm history has a separate key. The seven-day flow divides by seven. The runway scenario uses observed history capped at seven days and withholds any nonempty queue estimate under three days of evidence.

The read-only forecast on December 16 at 00:43:07 UTC found 3,641 open tasks, 132 blocked, 681 queue entries and 38 urgent entries. Its preceding seven days had 478 close events over 318 IDs and 27 verified deliveries. The last 24 hours were under the maintenance hold. A first forecast including a separate query for raw counts took 925 ms. For the baseline cutoff a separate three-read flow replay took 906, 230 and 227 ms after a 272 ms raw query. Comparing the ordered proof costs more than reading just close events. Each report shares a single read across its windows. The duplicate threshold remains cached for one hour.

Count task_new or capture once per ID in event order and join the current source tag and raw request. On the baseline day 710 of 892 (79.6%) had source discovered, 135 user, 32 followup, ten self, four escape-gap and one ahead. Of the 710, 330 had a “Consolidated on ” note. Removing those leaves 562 arrivals, still including follow-ups and possible duplicates. The snapshot shows 154 of that day's IDs dropped and five in done state. Across the week 1,619 of the 2,979 were dropped. Neither the raw arrival count nor arrivals minus verified closes measures growth of the queue. Do not project a finish date from these rates.

Of 20 active-file briefs carrying a CI trigger key and ci_jobs, 19 shared one key spanning 18 distinct recorded causes. The full set had 19 causes, including 13 briefs with class names. The replay demonstrated a different failing class triggering the same trial and an unrelated muted job replacing the first job identifier. Historical verdicts and stored keys are unchanged.

## December 16 UTC · Last 24 hours of maintenance

The 24 hours ending 00:45 UTC included 764 ordinary first-parent commits and 63 merges on the local build through c6f3ff2cb4. These include documentation, tests, rollbacks and recovered work. Use delivered outcomes for throughput.

|Full isolated run|Classes failing / total|Tests|Wall time|
|---|---:|---:|---:|
|3b1155af41|184 / 4,807|30,758|9,604.0 s|
|68d0c1bbfb|27 / 4,889|31,259|10,324.9 s|

The distinct failing class count fell 85.3%. The second suite took 7.5% longer and covered more tests. The test dependencies and isolation changed too, so this comparison cannot attribute all of the change to product fixes. Twenty-two of the 27 later passed targeted checks. The full run at bb44548c59 started before the last repairs. Recheck the final candidate before release.

## December 16 UTC · Inbox selection and local recovery

The paused Sampo inbox contained 818 independent captures. Of 16 with acceptance criteria, 12 were at runnable tiers. All 12 lacked steps. Two came directly from the user, one with scope and one without. Both representative shapes were stuck in the old writer. With the new selection and writer, two of two fixture requests reached planned status with their original checks. Assignment changes, edited function lists, missing steps and insufficient coverage stopped the write. None of the 818 had a recorded backlog decision of plan. The new path for that state raised eligible candidates from one to two in a separate fixture.

The inbox replay used a private copy of 10,938 active and 3,611 archived task files with an empty project metadata file, no network and no live writes. Both versions of the automatic sweep saw 565 previously swept items, classified another 181 and deferred 72. Neither joined any real pair, called a model, reassigned work or closed a task.

|Same input in one paired replay|f298ed7351|616e9177e9|
|---|---:|---:|
|Task folder listings|186|6|
|First pass|3.8586 s|1.4795 s|
|First write lock|2.5220 s|0.2918 s|
|View update lock|0.2760 s|0.4219 s|
|Following hour, skipped|0.1120 s|0.1988 s|
|Following day, no writes|0.6109 s|0.7862 s|

Moving path lookup after joins cut elapsed time on the first pass by 61.7% and time in its first write lock by 88.4%. The view lock and both repeat timings increased in this sample. The directory count and the regression test are repeatable. These single timings do not establish a warm-run speedup.

The serial recovery test used the real command with a simulated usage limit and a loopback model stub. One edit reached a strong close and counted once. Missing and revoked proof each received zero credit. The tests measure recovery and accounting only. Production verified throughput, latency, retries and model quality remain unmeasured during the hold.

The first attempt to extend Claude worker settings exposed 12 Kalevala failures. The unchanged branch reproduced the same eight errors and four failed assertions. A synthetic $0.20 job appeared to cost $0.45 when the $0.25 estimate was left in place. Negative offsets were rejected by strict readers, blocking subsequent calls. Across the Sampo project's 714 historical Kalevala rows, 92 were negative settlements, all older than 30 days. No live rows were changed.

Using the shared reservation until all jobs finish restored the test cost to $0.20. A failed no-spend round left the ledger empty and the full allowance reusable. A concurrent reservation from another project prevented overbooking the shared tower allowance. All 175 selected accounting, tower and integration tests passed after updating the lock test. We have no measured change in actual token spending per live wave.

Two native Ollama fixtures reproduced the blank-output issue. With thinking requested off, a reply cut after only thinking returned empty text. With it on, the existing retry lacked the bounded notes it expected. Both now report budget exhaustion on a single request. A well-formed nested tool argument round-tripped unchanged. That demonstrates only transport fidelity. The reported 28 of 44 malformed write calls in T-3568 still need a paired model trial. The model and GPU scheduling selection passed 113 checks with fake endpoints. No service, production profile or GPU setting changed.

A synthetic write with the observed `file content` key failed with a missing argument before 6dc5e152ab. The same script then wrote the correct file and passed the task checks. Without a recognized alias the original parser silently selected a conflicting body. The new parser refused that case. All seven alias tests and 171 combined checks passed. This is one recovered input shape. There is no measured gain on the 44 original scenarios.

## December 16 UTC · Contract coverage and planning cost

Read-only scan of the paused Sampo project using the structured consolidation marker and the existing member parser in core.py. The 330 hosts represent 1,769 original IDs. Of these, 325 hosts were planned, four active and one verifying. No host declared meta.batch. Of 330, 304 had no criteria or steps. None of the remaining 26 had an acceptance line beginning with the required original ID. One mentioned an ID elsewhere. Earlier evidence about the reciprocal links is unchanged.

Before 2c8d553641 the two-request fixture could close with a successful existence check on README.md. A generic check alone, an omitted declaration, a labelled result without a check, and stale evidence for one member now fail the strict close. Current proof for both closes the parent once. Binding a command to a result cannot establish that the test is semantically adequate.

Repeating the first-match walk on the same 681 entries gives 129 possible merges (123 direct retries), 79 dependencies, one unplanned, one wait, 26 derivable large tasks, 185 unresolved without scope, 167 scoped with plan gaps and 93 other entries. Five more incomplete plans are visible. The 93 are not guaranteed runnable. Of 300 fillable briefs with 1,406 originals, 213 already had interpretation text in the template. The source contained 83,620 characters before clipping. No input was sent or task changed.

The fit estimate charges 512 reply tokens for a plan plus 64 for each additional original still missing a check. A sample of 89 check lines including a label had a median of 173 characters and p90 of 257. The estimate uses roughly four characters per token. The single oversized head remains subject to ordinary context admission. The replay used the same queue order, full autonomy, the existing scope and template logic, a 362-character check hint, up to eight briefs and a 4,096-token output ceiling. It intercepted requests before generation.

|Context|Revision|Calls|Estimated input tokens|Briefs in groups short of the new reply estimate|Smallest spare reply budget|
|---:|---|---:|---:|---:|---:|
|4,096|2c8d553641|117|207,245|175|−1,155|
|4,096|94049727eb|153|216,281|0|1|
|4,096|dd0599c152|147|202,442|0|28|
|8,192|2c8d553641|46|175,957|283|−2,928|
|8,192|94049727eb|62|176,353|0|0|
|8,192|dd0599c152|62|165,167|0|0|
|16,384|2c8d553641|38|171,966|296|−4,608|
|16,384|94049727eb|61|175,969|0|0|
|16,384|dd0599c152|61|164,749|0|0|

Deduplication reduced the budgeted requests' estimated input by 6.4%, 6.3% and 6.4%. Relative to the first row of each window the net reductions were 2.3%, 6.1% and 4.2%. More calls were necessary under the revised estimate. One preparation pass at 8K took 5.66, 6.49 and 6.82 seconds respectively. No claim about generated correctness, inference latency or billed savings follows. The separate startup replay failed at 1,558 bytes against 1,450 before 6f4ad11237. The four-name routine line alone fell from 260 to 98 bytes. The session replay and cloned-config notices both passed with the existing limits.

## December 16 UTC · Explaining the proof gap

The Sampo ledger was read in physical order for the intervals ending December 14 at 23:30 UTC, upper bound excluded. Resolve each ID against the current active or archived brief. The report stores counts only. A later reset removes the close. Otherwise, a new close replaces the previous decision and the first invalidation of an earned delivery supplies its reason. The columns after Verified partition the remaining distinct done IDs.

|Window|Distinct done|Verified|No current close gate|Weak or ordinary close|Later edit|Later gate refusal|
|---|---:|---:|---:|---:|---:|---:|
|24 h|37|10|27|0|0|0|
|7 days|244|27|134|42|27|14|
|21 days|1,012|27|849|95|27|14|

In the 21-day window, 1,264 IDs had a task_done event. Of those, 1,013 currently have status done. One later reset left 1,012. Looking up archives did not change this sample. The old maintenance script could credit an explicit done event even when the task was currently open. Its regression now scores zero of one instead of one of one. The one-week totals and all four reason counts agree between scripts/sampo_flow.py and sampo runway. On one replay the status lookup and ledger count together took 0.97, 1.44 and 2.65 seconds respectively.

The older close events did not carry explicit close_status. Some predate gate logging. These counts measure the strength of recorded evidence. A close without proof is not necessarily an implementation failure. The events include notes written from other directories. The closer's own root CHANGELOG.md remains exempt. A similar-looking name alone does not authenticate a checkout, so no retrospective delivery credit was granted.

The first solving replay across 28 days found 27 verified closes. Seventeen first encountered a gate refusal, three a review request and seven had no recorded failure. The medians from observed focus to close were 3,996.3 minutes (11 samples), 8,276.7 (three) and 1,508.2 (three). These times include waiting. No complete matched session usage was present for the 27. Missing session, token and turn measurements are unknown. No existing record establishes that a past builder saw the new pointer.

## December 16 UTC · Cold suite and follow-up

The isolated run at bb44548c59 finished 4,945 classes and 31,709 tests in 11,007.7 seconds. It reported 25 failing classes and 38 distinct failing methods. Compared with 68d0c1bbfb, 23 methods failed in both, 19 previous failures were absent and 15 were additional. Failing classes fell from 184 in the initial 4,807-class run to 25, an 86.4% reduction in count. Elapsed time rose 14.6%. The suite, dependencies and isolation changed. The result is still red.

At 0a70b541bd the two-worker replay of 17 affected classes and eight supporting classes passed 161 tests in 93.3 seconds. Another 17 affected methods in seven classes passed in 4.101 seconds with the original system ownership visible, isolated file access and Internet sockets disabled. This includes the interpreter ownership check. The saved guard regression passed in two reruns. Its earlier failure to exercise a case remains unexplained. The tool fixtures reproduced a failure with /nonexistent present despite rg being installed. Explicitly empty tool search passed in that environment.

The 24 classes with later passing evidence are not a clean full run. The factory review record still names a different code ID. A new two-worker cold run of 4,965 classes started at 02:02 UTC on 4f3d65d0bb. Test output is isolated from Sampo services and production state. Do not combine targeted successes with unfinished runs. The 129 maintenance tests and 41 targeted checks of the reporting changes passed separately.

## December 16 UTC · Reviewing the factory and testing recall

The last written factory review described 209e33d65f22 at 502b1c114d. Revision 22944c62bd changed the identifier to f06c817af87c without a new entry. The paused build at d2e03d598f hashed to 82d000fa0054. Looking only at that last one-line delta would miss eleven files changed since the last narrative. The [local review](factory-security.md#re-stamps) includes the independent source review and the subsequent fixes. It does not provide protected-branch approval.

* Before 2beb80d6c2 the mocked installer wrote the data folder to both service files and left its name out of the warning. After the fix the warning shows names only. Nineteen focused and 549 broader tests passed on the installer change.
* Both optional machine fields could overflow an exact-size report. Thirty-two tests passed after c986cc05c1. The isolated test hub held the same session before and after a project downgrade. Both deploy and rollback moved from an authorized request with no configured runner to a role refusal. Seventeen checks passed.
* A provider-key change pins the directory across each operation and requires managed files. The isolated merge candidate passed 244 checks. Both reviewers calculated 2d8120ee59d3 from the source. A further 221 checks including the shipped record and record-edit rule passed with the disposable checkout's foreman/build ref pinned to d2e03d598f. The runtime still refuses bytecode caches. These tests do not establish that a running installation is ready.

The read-only queue replay resolved 684 completed FIX candidates by status, recorded strength and lane metadata. The last 5,000 events included proof for zero candidates. Looking back 28 days found seven with proof, six outside the evaluation holdout and one with a current lesson or confirmed hypothesis. Its touched files overlapped five of the 681 entries. No historical prose was inserted. Use the latest proof, sensitivity, current status, retirement and holdout checks before suggesting even a task ID.

|681 lookups with the same loaded briefs|Last 5,000 events|Incremental proof index|
|---|---:|---:|
|First lookup|12.63 ms|1,204.60 ms|
|Following median|12.24 ms|8.74 ms|
|Following p95|13.78 ms|10.45 ms|
|Total including first|8,525.55 ms|7,289.69 ms|
|Suggestions|0|5|

The paired run read the paused project under a read-only mount, with its cache redirected to temporary memory. An independent cold index took 1.168 seconds and occupied 2,198 bytes. Total time dropped 14.5%. This tradeoff favors repeated use. The file is disposable. The tests cover a gate, check and close in separate checkpoints, an intervening edit, interrupted cache, replay, post-close note and 28-day expiry. Seventy-nine checks passed. No model was invoked.

## December 16 UTC · Candidate replay and remaining proof

At b791401932, 318 tests across 33 classes passed in 121.5 seconds. These include 18 of the previously failing classes. Seventeen methods covering the other seven passed in 8.373 seconds with original system ownership, a private home and only Unix sockets. All 130 maintenance tests also passed. The shipped factory record matched the reviewed source, with d2e03d598f available as the actual integration base. These checks cover the 25 previously failing classes from bb44548c59. The full cold run on 4f3d65d0bb began before the factory and file selection changes.

Run scripts/sampo_trial.py --count 500 --batch 25 --width 2 in an isolated checkout with a private home and no network. At 1d14bdcfe8 all 20 repositories reached two workers. The run exited successfully at 02:28 UTC with 500 launches, 500 verified finishes and zero retries, stalls, unmatched launches or unresolved blocks. Each task failed a check, committed a repair and passed the same check. The harness compared the recorded proof and committed file to the expected result. End-to-end elapsed time was 638.776 seconds versus 638.368 in the previous repeat, 0.06% longer. Time inside the runner summed to 563.734 seconds across the 20 batches. A separate cold suite was running concurrently.

The worker is scripted. No inference or real inbox work occurred. There is no production step latency distribution, model usage or post-repair live daily rate in these results. No production runner was resumed.

## December 16 UTC · Worker test commands

T-14317 named T-5015. A read-only replay of the command check for python3 plugin/tests/run.py test_steward_stall under that lane's root and confinement returned state-direct on the .sampo mirror. Plain python3 --help and the corresponding task description passed in the same context. The current runner passed. The quoted worker regex from T-12808 also passed, including the added case for a plus sign. A bare extglob next to a quoted expression was refused. The named test_guard -k ExtglobQuoted selection now runs one test.

For the timing experiment run fmguard.check on the focused command from the repair root with the same project root, a private home and scratch, a task and no grants. Scrub interpreter path variables. In each of 21 rounds start three fresh interpreters with distinct empty temporary filesystems. Bind one revision of fmguard.py at a time over the same script path and reverse the order every round. Measure only the call with perf_counter. Each decision must allow the command. Report observed ranks 11 and 20. Other test jobs were running.

|Checker version|Median ms|p95 ms|
|---|---:|---:|
|67746dedf5|814.099|871.969|
|2cd1d41f42|642.263|703.671|
|dc25121b0d|489.045|539.964|

The cold check fell 39.9% at the median and 38.1% at p95. An earlier two-way replay of the first optimization alone showed 717.296 to 605.166 ms and 765.214 to 615.539 ms. Repeating inside the same interpreter hit the existing verdict cache, with a baseline median below 1 ms. The numbers above measure cold checks only. They exclude test execution and model time. Checking a proposed runner on a denied wide command can now incur this extra cold check.

The state scan of the current runner made 1,116 classify_write calls including 1,022 on the working directory. After dc25121b0d it made 97 including three on the directory. One decision covers bare strings. Explicit paths still get their own checks. The name-flow regression reduced module walks from 16 to one on both the read and write cases. Nothing about a verdict is shared between scans by these changes.

The first advice change passed 984 tests in 454.1 seconds across test_hooks, test_builder_wide_check and test_steward_stall. A copied runner then exposed a second check on TMPDIR. The final integrated selection including both guard optimizations, the environment check, the inventory and focused worker cases passed 457 in 110.1 seconds. An earlier 419-test selection exercised the first guard change. These selections overlap.

The [lane census](LANE_REVIEW.md#december-16-utc--test-runner-compatibility) returned the same JSON before and after batching. Elapsed time on one read-only pair fell from 11.986 to 10.026 seconds. Git processes fell from 837 to 84 for 754 registrations and 81 distinct blobs. This reports risk, with no new live closures.

## December 16 UTC · What reaches a worker

I parsed regular, non-symlink T-*.md files under the paused Sampo project's tasks directory read-only. Of 1,814 with a runnable status, 1,442 had a step, acceptance and a verify command for every criterion. Blockers and consent can still prevent dispatch. I compared 8dcb6ed9c8 with f6b9c9087d and 69f33a77c7 and repeated the measurements after 0fdb4126e3.

|Measure|Before|After|
|---|---:|---:|
|Complete commands in the corresponding JSON item, out of 4,708|359|2,143|
|Command marker with incomplete command|1,177|0|
|Briefs with at least one full command|275|1,315|
|Briefs with every full command|104|856|
|Briefs pointing to the complete criteria|1,338|1,129|
|Median / p95 characters in the criteria summary|347 / 478|310 / 466|
|Characters across all summaries|480,483|481,449|
|Smith briefs with all assigned paths visible, out of 1,221 scoped|123|1,074|
|Smith briefs with no assigned path visible|734|0|
|Missing path occurrences, out of 6,378|5,391|831|
|Scoped briefs missing paths without a direct lookup|1,098|0|

For the first comparison decode the first JSON array in serve._criteria_summary. Match the full verify_of result at the corresponding index. A partial carries a verify marker or delimiter but misses the full command. Only three items can be inline. The exact criteria lookup remains available. Of the 4,708 commands, 628 were at least 120 characters and ten would be changed by redaction.

For Smith, search literally in the title, unfinished step text, criteria and their commands, then include core.worker_target. This counts even incidental path mentions. It excludes subsequent tool calls. 882 briefs had extra request text and 21 had extra non-goals. Total first title bytes of 175,455 became 438,800 bytes of bounded context, about 183 extra bytes per task before framing. At the CLI boundary a pretty-printed brief_detail plus metadata alone occupied 6,532,474 bytes. The compact worker projection took 3,066,477 bytes, 53% less. The old projection is a lower bound without blockers. Transport bytes are separate from model tokens.

Of 1,003 plan_verify and 125 verify_gaps rows, 88 parsed list entries had unbalanced quoting under shlex.split. With 85141eb927 there were 27, all in plan_verify. All 125 stored warning lists were empty. The false green was reproduced in a fixture and no live false close is attributed to this defect. Quoting measures parseability only. Old delimiter ambiguity cannot always be resolved. The raw files remain unchanged. A save and reload of a synthetic gap on a quoted comma, followed by an exit-zero evidence record, produced one green record before and zero after. The latter was inconclusive. Affected checks passed 219 tests in 73.0 seconds across 22 jobs. Earlier focused runs passed 146 and 313 tests. These selections overlap.

### Audit waits and cost attribution

In the recent 45 MB Sampo ledger sample, 384 missing-audit refusals affected 90 tasks. 48 had more than three. There were 158 instances beyond three per task, an upper bound on avoidable work since a tip or diff change can start a new sequence. A repeated no-audit fixture now builds one scratch checkout instead of two and leaves a slot for another lane. The changed-tip, changed-proof and stale-audit cases still require close checks.

In synthetic project and sibling folders, reported turns changed from two including unrelated activity to three from the project, lane and worktree. Three subagent files stayed unopened for turn counts. For usage, the digest median changed from 30 to 20 and 250 input tokens included 50 from a matching child while excluding 900 from a sibling. A shared parent was resolved once over 100 lanes. A matched paid rival receipt of $0.08 lifted a two-lane median $0.04 once. Unpriced cost stays unknown. The combined integration selection passed 289 tests in 156.9 seconds.

## December 16 UTC · Queue growth, cache reuse and postmerge cost

The held Sampo project had 2,048 postmerge records at cb7b7d2881. Of those, 1,303 were pending, one running, 608 green, 68 inherited, 36 reverted and 32 settled. All 459 quick merges used UTC strings for their creation times. The tests below used a read-only mount and a disposable index, or private test repositories. The live queue did not run.

|Operation|Old|Repaired|Workload|
|---|---:|---:|---|
|Quick-merge scheduling decision, current unmarked state|23.744 ms|26.231 ms|One scan in both versions, median of three|
|Same, simulating the seventh-last quick merge as the last successful check|11,053.984 ms|26.375 ms|Median of three, 460 full scans down to one|
|Candidate window, actual unmarked state|943.9 ms|63.1 ms|One paired replay, 459 Git ancestry checks down to 32|
|Overdue verification warning on first read|82.107 ms|28.259 ms|One call each with a fresh index|
|Same warning, repeat p50 / p95|53.319 / 68.039 ms|0.049 / 0.064 ms|21 calls per revision, sorted ranks 11 and 20|
|Conflict result accepted after a changed class list or branch moved|2/2|0/2|Injected concurrent changes while a test passed|
|Class skipped as green under changed inputs|3/3|0/3|Same Git tree and cache, changed HOME, config root or Git marker|
|Old full-suite result accepted after home changes|6/6|0/6|Five environment roots and a parent Git marker|

For fastmerge.shape_due, compare cb7b7d2881 with e14a25df74 using the same project snapshot. Count calls to lanes.pm_records and override only read_meta's shape_green for the second case. Six newer merges are due by count. The slower first row was a 2.487 ms difference on three observations with no change to scan count. The marked case cost 99.76% less time. The older age test raised TypeError on a current timestamp when one to five rows were present. The new tests include the exact age boundary and a numeric legacy timestamp. The separate ancestry replay evaluated HEAD at cb7b7d2881. The previous full filter and the reverse walk returned identical lists of 32 SHAs.

For lanes.pm_stuck_line use the same postmerge folder mounted read-only, with postmerge.idx outside it in a new private directory. The 153-character output matched on every read, SHA-256 prefix b7bf1f876b3f0b. The first pass reads records once instead of three times. Repeat calls read at most three named rows per group. The index grew from 63 to 264 bytes in this fixture. An atomic change, a new age threshold, a clock reversal or five minutes invalidates it. This view cannot confer verification credit. In _pm_settle a single conflict now needs two individual record reads, in place of two whole directory scans. The test also moves HEAD during a cached Git session.

The T-14394 regression used the real standalone runner and a zero sampling rate in its disposable test copy to force deterministic reuse. The unchanged control still reuses its pass. Each changed environment ran its failing assertion. A fresh tree snapshot takes the metadata check once, including when publishing results. The separate full-pass fixture exercises reuse at verification and release. This guard keys user roots and Git marker metadata. It does not hash arbitrary configuration contents.

### Two-agent batch

* T-12447 reproduced 11 distinct filings on an allowance of ten after earlier tasks closed. With a surviving prior brief the repair kept total filings at ten. With no surviving brief and the allowance spent, new filings dropped from one to zero. Exemptions and the fallback after a failed budget read remain.
* T-10154 replayed five independent concerns, each seen six times. All five formerly filed in one pass. Three, two and zero now file over three passes with no new input, without a duplicate escalation or blocking a reopen. This spreads intake rather than removing legitimate work.
* T-14275 found 65 closed task records with a recorded branch and an unreadable HEAD diagnosis. The matching fixture cut repeated diagnostics from 65 to zero with one branch listing. Restoring the same tip triggers a fresh check.
* T-11640 rejected three invalid CHANGELOG drafts, skipped a fourth writer call and made no attempt to commit until corrected data arrived. The old fixture reached the commit step with a refused draft. The diagnostic names the rule and omits the rejected text.

### Three-worker pipeline smoke check

At f4faf3cb96, `python3 scripts/sampo_trial.py --width 3 --count 100 --batch 25` in an isolated checkout completed 100 of 100 scripted tasks in 130.538 seconds including setup. All four independent batches reached three workers. Times in the runner were 29.365, 28.873, 27.860 and 26.075 seconds. The script required one launched session and verified delivery per task, a failed check before repair, a green check after repair and the expected committed content. There were zero retries, unmatched launches, blocks and stalls. This checks orchestration and evidence under scripted work. It cannot measure model quality, input tokens per delivered live task or sustained throughput.

## December 16 UTC · Replaying real Sampo work

Counted the paused Sampo project with `order_queue(lane_view(briefs, None))` and distinct IDs in its inbox. The main queue holds 681 IDs (680 plus focus). Its 85 entries marked merged all occur in first-parent merge history without a recorded undo. The inbox contains 818 IDs. A later ID join confirmed the two populations are disjoint. No agent ran on a managed project.

|Measurement|Earlier|Later|
|---|---:|---:|
|Repeated test cases across 32 criteria on 18 merged tasks|563 executions requested|433 unique, all passed in 200.7 s|
|Local Git proof tree computation on two revisions|11.159 / 11.201 s|0.047 / 0.047 s|
|Isolated T-12311 finish preview, one cold observation per build|39.413 s|19.779 s|
|Prior refusal holds on the same 85 merged records|24|23|
|Stale or invalid verdicts reused in three fixtures|3|0|
|Equivalent merge tree calculations for three attempts|9|6|
|Archive scans during four adoptions|4|1|
|Worker bookings against two available slots|4|2|
|Empty batch calls in the planner fixture|6|3|

`code_tree` produced identical hashes on d48daaea40 and 58bf6109cc before and after the optimization, excluding 17,771 paths, with two further observations of 0.047 and 0.048 s. It used 23.092 s of the initial preview. Previews at 3bd9e1f5d7 and e9bb319a3a also differ by other changes. The ledger and worktree scans remain expensive. The [replay record](LANE_REVIEW.md#december-16-utc--acceptance-replay) identifies the tasks and outstanding checks. No live completions were recorded. The 10 verified deliveries per day and other production figures in the opening comparison have no new post-restart sample.

## December 16 UTC · Failed closes and test discovery

Measured from the Sampo ledger between Nov 1 at 04:16 UTC and Dec 14 at 20:53 UTC. There are 1,016 close_affected events with nonzero elapsed time. Of these, 903 returned zero, 84 returned one, 28 timed out and one was terminated. The 70 exit-one rows longer than 240 seconds cost 61,815.6 seconds (17.2 h) in total. They include both attempts where applicable. The ledger lacked per-attempt fields, so the avoidable share of that time is unknown.

|Check|Before|After|
|---|---:|---:|
|Whole linked commands after one slow red, including the first run|2|1|
|Whole commands for a rejected test name|2|1|
|Fast red attempts with a recorded count|0 of 2|2 of 2|
|Uncovered runner fixture silently omitted a selected file|1|0|
|Files with malformed import names in a 963-file snapshot|92|0|
|Stem computations per map build in the instrumented fixture|3,905,179|3,267|
|Median wall time of that fixture, 3 runs|3.204 s|0.639 s|
|Wiring scan, same source tree|28.76 s|20.75 s|
|Repeated index builds for the unchanged module fixture|2|1|

The map fixture used the checkout's 22,362 tracked paths, counted stem calls and stubbed unrelated Git history, gates, library cards and import indexing. All three runs in each group gave the same sorted-link hash prefix `4438031cd7f4eda` for 816 entries. Times include instrumentation. This measures one phase, not all of `sampo map`. The census replay over 4c857b25fe compared the complete rows, skips and sorted function status pairs. The SHA-256 was `ecf36d6db5b9ee3eaf63bcc4d24457250040bd83ef7ae80eea36adbd4e85137f` in both runs, with 2,058 rows, 5,721 statuses and no skips. Peak resident usage was about 1 GiB in both cases.

## December 16 UTC · Recovery and selection costs

These are measurements from private copies of Sampo. The owner's pause still applies. No live task crossed the gate during this interval. The historical verified rate, latency, token and retry denominators above remain the production baseline.

|Check|Before|After|
|---|---:|---:|
|T-10453 compact shadow tests that wrote to the runner's state instead of their private fixture|7|0|
|T-5841 outstanding misses from two evidence commands|4|2|
|T-12271 paths inferred from adjacent input redirections in the regression case|3|0|
|T-14454 repeated equal field sets, saves / exports / view refreshes|3 / 3 / 3|0 / 0 / 0|
|T-14454 records changed by an ambiguous reset in a collision fixture|2|0|
|T-8620 reviewer calls in a three-entry cache trace|5|4|
|T-14043 standing test modules on a rebuilt map of 46ade68f02|287|281|
|Six Smith scenarios reached by rule or map selection for fastmerge.py|6|0|
|Same scenarios reached for smith.py, models.py and cli.py, each|6|6|

The T-10453 trial took 1,170.82 s end to end. Its close_affected row charged 1,144.6 s and listed 11 failures. Seven came from CompactSecret, four from the shared stale checks described above. The isolated replay of the compact classes passed 16 tests with the outer directory untouched. This establishes a fixture repair only.

For T-14043 I rebuilt the map before and after on the same checkout. I compared rule_test_names, tests_for and _hub_tests. Other edges can still add a test. Timings saved by the earlier two-task runner sum to 325.05 worker seconds across the six modules. Overlapping runs, the timing cache and different source trees preclude subtracting that figure from an end-to-end duration.

## December 16 UTC · Merged work, inbox and repeated checks

At b2166f8fa2, read a private copy of Sampo's own task index. Each nonblank criterion command counts once per occurrence. The allowlist accepts named Python runner tests with optional literal filters and a positive deadline. Only select a command if every selector exists. Include every method in discovery before combining tests at the class level, then compare a fresh selection to the exact requested method IDs.

|Cohort|Tasks|All criteria selected|Selected criteria|Unresolved|Other or missing|Method matches|Unique|Repeated|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Queued with a merge marker|85|62|178|0|56|11,131|6,894|4,237|
|Full queue, including that cohort|681|165|606|524|382|72,728|15,005|57,723|
|Open inbox|818|6|7|3|39|154|114|40|

There are 234 criteria in the merged cohort, 232 with commands and 191 different nonempty commands. Of the 178 selected references, 149 are distinct. Sixteen references impose a specific deadline of 550, 560, 850 or 1,100 seconds. A shared diagnostic does not certify those deadlines. All 524 unresolved queue selectors belong to 92 planned tasks. Many may be requirements for tests still to be built. Captures with no acceptance criteria add no rows. Do not sum overlapping cohorts or turn a coverage count into throughput.

At 22ae4351ac eight of the selected requests had no target. The first batch contained 6,877 unique methods for 11,108 matches across 955 classes. The eight restored checks ran together in 9.9 s on b2166f8fa2. Other selectors also gained methods between revisions, so these two runs cannot certify a later checkout. An independent three-capture run through scripts/sampo_queue_checks.py selected the same 20 methods three times and ran 20 once, all passing in 7.8 s.

### T-11985 close probes

The acceptance step ran first. The first linked runner was Python. The second was a plugin check and the third a repository-wide invariant check. The runner's green record on its own cannot prove the composite succeeded. Limits were 5,400 seconds unless noted. These are wall times under changing host load.

|Revision|Total seconds|Linked seconds|Tests run plus cache hits|Worker slot seconds|CPU seconds|Result|
|---|---:|---:|---:|---:|---:|---|
|e6df0dd799|1,724.59|1,670.8|6,375 + 5|4,878.6|3,334.14|9 failed in 3 classes|
|fb8df3cc71|895.68|851.3|4,169 + 5|2,452.6|1,612.89|Python green, next program unavailable, exit 127|
|b2166f8fa2 plus 13901427d6 source|58.94|0|0 linked|0 linked|0 linked|Absent UI runner refused before launching, 40 s guard|

The first two timings differ by 48.1% overall and 49.7% in worker slot time. These are two failed closes with different failure points. The last case saves a whole doomed launch. The shorter limit never fired. The separate UI verification ran offline with a private home and read-only executable. All 275 tests in 13 files passed in 18.26 s. The replay scope change and the newer end-to-end run are recorded separately.

The previous cold suite at 4f3d65d0bb ran 31,918 tests across 4,965 classes in 11,218.8 seconds, used 19,143.6 CPU seconds and had 14 failing classes. No classes were left out. Individual repairs and environment checks on newer builds do not constitute another cold suite.

### Recovery and queue overhead

The last 45,000,000 bytes of the paused Sampo ledger contained 104,275 complete JSON records and six damaged rows after discarding the initial partial line. This covers December 12 at 19:28:54 through December 15 at 01:09:43 UTC. Of 3,929 resume parks, 2,601 reported growing orphan ages for 143 tasks. Replay the recorded reason prefixes in order, assume an active task with the same retained lane and reset on any other event for its task. Exact text matching would write 2,600 times. The new rule would write 625 times, down 76.0%. This is a replay of logged fields, which have a 200-character limit.

Twenty disjoint windows of 5,000 valid rows produced 12 alerts for a delayed landing and one for repeated idle stops. No unresolved closed blocker was observed in this sample. The replay took 9.57 ms per window for analysis alone. Synthetic cases cover the unresolved blocker, release, held land, new work and grouped landings.

## December 16 UTC · Complete linked command on b2166f8fa2

The composite in the T-11985 trial exited 0 in 917.6 s on one attempt. Its first runner recorded 713 classes, 4,179 tests run, five cached, no failures or omissions, 866.8 s elapsed, 2,533.3 worker seconds and 1,683.11 CPU seconds. The final runner after the UI check recorded 22 tests in three classes, all passing in 31.4 s. The five acceptance tests ran separately in 21.5 s. Final lookup resolved the scratch root to a second project slug and failed at 967.79 s. The next harness uses pin_slug with a check of the project ID and exact task before spending the linked budget. No live mapping was changed.

## December 16 UTC · Shared run and a verified task replay

The paused snapshot still has 681 main queue entries, including 85 merged tasks, and 818 inbox IDs. The sets have no IDs in common. No production close or post-repair day was observed. The live before and after table near the top remains the comparison for daily delivery, step p50/p95, tokens, errors, readmission and stalls.

|Measurement|Earlier attempt|Later attempt|
|---|---:|---:|
|T-11985 elapsed, s|1,724.59 failed at e6df0dd799|947.80 done, strong at b5f15f2e80|
|Affected command, s|1,670.8|881.0|
|Largest Python run, tests run + cached|6,375 + 5|4,181 + 5|
|Classes in that run|992|713|
|CPU seconds in that run|3,334.14|1,651.58|
|Occupied worker seconds in that run|4,878.6|2,423.8|
|Draft worktree creation, three trials, ms|872.4, 873.3, 856.3|39.2, 30.6, 31.9|
|Speculative checkout logical bytes before plan|266,850,643|39|
|Synthetic gate wait with 200 ms cap|29.25 s|0.20 s|
|Synthetic full-pool wait with same cap|30 s|0.20 s|

The elapsed difference is 776.79 s (45.0%). Both the selected work and the result changed. There is no matched successful old close. On the copy the final ledger has one successful affected attempt with zero failures, an ordered task_done, 947.8 s in close_steps and no step token charges. Verify took 21.3 s and the affected stage including overhead took 894.2 s. The three Python receipts total 4,204 run and nine cached, zero omitted. Acceptance ran five, the largest run took 831.7 s and the last ran 18 plus four cached. The linked UI check also passed. No waiver, skip or unproved criterion was recorded. This measures verification of existing work. It excludes generation cost, agent response time and live daily throughput.

On 22ae4351ac, 11,108 request matches collapsed to 6,877 distinct methods (4,231 repeats removed, 38.1%). Running all selected methods in 1,136 jobs across 955 classes took 2,115.1 s, 4,843.94 CPU s and 6,213.3 occupied worker seconds. At least one caller waited for a slot in 2,057.1 elapsed seconds. Some workers were busy during those waits. No selected method was omitted. Three named failures affected four of 178 criteria. Eight more criteria had no complete selector. 166 had no named failure and 56 of 85 merged tasks had every criterion represented without a named failure. The eight missing selections ran separately in 9.9 s after discovery repairs. A later 130-test batch passed in 110.7 s including all three previously failing cases, on 4fff2cc06c with the marker lock and omission reporting patches. These are diagnostic results only.

### Historical builder scorecard

A first read-only metadata scan found 4,131 done IDs, 4,097 with finish records and 36 visible in the 50,000-row tail. The actual report in 16b45a4c27 excludes recorded local attempts before measuring the comparison cohort. A read-only replay of the updated join took 4.82 s. The earlier figures use the previous tail and finish-as-landing rules on the same cohort.

|Group|Tasks|Earlier first passes and inferred landings|Checked first passes / measurable|Independent landings|
|---|---:|---:|---:|---:|
|No local attempt recorded|4,129|36|3,364 / 4,095|1,817|
|M/FEATURE subset|1,071|7|869 / 1,069|422|
|S/FIX subset|1,156|6|1,024 / 1,154|499|

The legacy Claude column groups done tasks without a recorded local attempt. It cannot identify the actual author. Only three distinct local tasks appear in the bounded attempt log, with no recorded landing. This is insufficient to infer relative model quality. The 34 missing observations are unmeasured. A zero-run finish is measured as unsuccessful. A change request or a failed initial check precludes first pass even if a retry passed. A merged lane or lane_landed event supplies landing evidence separately. None of these fields substitutes for the ordered delivery audit.

### Cross-check on 7d19feafb3 and 926dd86e5f

Reading the queue and inbox separately yielded 681 and 818 IDs with an empty intersection. The combined diagnostic took 7.62 seconds and exactly matched the union of the two per-task reports including every method ID, status and deadline. Across 1,499 entries there were 1,107 without acceptance entries (305 queue and 802 inbox), 159 with no named check selected, 61 with partial coverage and 172 fully represented by named tests. Of 1,561 criteria, 616 resolved, 524 had unresolved selectors and 421 had unsupported or absent commands. Discovery would execute 15,211 distinct methods for 73,076 matches, avoiding 57,865 repeats (79.2%). This is a selection count. No such 15,211-method run was claimed. Separately, discovery for the 85 merged tasks found 6,900 unique methods, 178 selected criteria and 56 outside the named runner.

Focused retests now cover the 14 failing classes from 4f3d65d0bb. In a private checkout with original system ownership the native batch passed 89 with three skips in 143.54 s, including the installer. A 36-test batch in 100.1 s covered PromptSiteInventory, BoardSurfaces, ConfigDir, LazyPatterns, ShippedReviewRecord and WiredVerb. Six more classes (five worker interpreter classes and FrictionFalseBlocks) passed with the two shell command-line readers repeated in a private PID namespace. Those readers need their own children's /proc entries. GuardAgainstBash needs nested sandbox support. The last three classes passed the five selected methods in 28.0 s under that namespace. The first attempt under filesystem confinement could not perform these operations and failed. No assertion or test was suppressed to produce a pass. No clean full-suite claim follows.

Additional Sampo-only checks outside the named runner included 503 passing tests using the appropriate pytest, unittest and runner working directories, 28 static assertions and a shared compile check for four requests. Full unfiltered runs, contextual affected-file checks, external grades and missing commands still need their own evidence.

## December 16 UTC · Recovered checks and local model routing

The Sampo snapshot still contains 681 queued and 818 open inbox IDs. At ce6dcfacae the combined diagnostic took 7.66 seconds. At 6ee4a5d822 it took 8.85 seconds with one additional regression method. Run scripts/sampo_queue_checks.py in an isolated Sampo checkout against the read-only project directory with --scope all. Count each criterion once before sharing exact method IDs.

|Discovery measure|Before this batch|6ee4a5d822|
|---|---:|---:|
|All criteria select named tests|172|173|
|Criteria with a selection|616|639|
|Unresolved named criteria|524|501|
|Unsupported or missing commands|421|421|
|Method matches|73,076|73,701|
|Distinct methods|15,211|15,422|
|Repeated selections|57,865|58,279|

The new scan found 851 distinct supported requests. 66 tasks have partial selections, 153 have criteria but no selections and 1,107 have no acceptance rows. First check whether there is an executable contract. An open inbox entry may still be only a capture. The 79.1% reduction is in repeated test selections. Wall time, CPU savings and delivery counts require separate measurements.

A second traversal of the commands compared core.no_such_tests against the runner's per-criterion results. All 361 warnings across 54 tasks corresponded to unresolved selectors. Zero selected criteria were excluded. One filter matched the module's own name. That warning leaves the command usable.

Six new routing cases failed on 6e5de97d8d. Four compatible Smith requests were refused and two disallowed planner requests were counted as attempts. On 357ed74b04 the fake endpoints received one request per eligible case and none for the excluded jobs. The blocked planner calls made zero budget records. A separate structured choice went to local first with zero requests to the cloud stub. The wider model group passed 387 checks in 112.5 s. No paid traffic, local inference benchmark or change in live daily rates is implied.

For a direct check at ce6dcfacae, take the 25 newly selectable requests relative to the earlier queue-657 snapshot, then add any remaining T-6666 methods. Of 385 matches, 331 were unique. The main integration group already included 165. The other 166 passed in 120.9 s in 15 jobs with two workers. A separate presentation test in the main group failed on a silent cut, fixed in 6ee4a5d822. The snapshot is a private input for diagnostics. Do not attribute a receipt for any live close to this cross-revision comparison.

## December 16 UTC · Measured recovery on a4a87695e6

I ran the same Sampo-only queue and inbox snapshot through scripts/sampo_queue_checks.py --scope all on two private copies at 2c0028479d and a4a87695e6. The 681 queue and 818 open inbox IDs, criterion ordering and 851 distinct supported requests were unchanged. The before scan took 7.64 seconds and the after scan 9.77 seconds with concurrent tests. This scan gained coverage. It did not get faster.

|Recorded diagnostic|Before|After|
|---|---:|---:|
|Selected checks|639|684|
|Unresolved named checks|501|456|
|Of those, missing module|361 on 54 tasks|319 on 47 tasks|
|Valid selections excluded by the missing-module test|0|0|
|Other or unsupported commands|421|421|
|All criteria select named methods|173|177|
|Partial / none selected|66 / 153|69 / 146|
|No acceptance rows|1,107|1,107|
|Matched methods across requests|73,701|74,413|
|Distinct methods|15,422|15,641|
|Redundant selections|58,279|58,772|

All 45 status changes went from unresolved to selected. The 657 matches reduce to 438 unique tests on 12 tasks. Each was included in the combined selection. No full-day values are inferred from that diagnostic.

|Production measure|Last complete day|Post-change under maintenance hold|
|---|---:|---|
|Verified deliveries per day|10|No new day observed|
|Recorded step p50 / p95|111 / 96,773 ms|No live steps|
|Tokens per done / per verified ID|7,097,751 / 26,261,679|No live denominator|
|Explicit tool error / readmission rate|0.76% / 44.6%|No live denominator|
|Distinct stalled tasks|11|No live session observed|

### Cold local serving on the RTX 5070 Ti

On December 16 at 07:06:22 and 07:18:19 UTC I used new private profiles for two already installed Ollama Q4_K_M models, one at a time. One fixed counting prompt and a 64-token limit per model, no project context, no external request, no profile activation. Before each request the server reported no resident model. Both reported a VRAM share of 1. The GPU returned to 15,075 MiB free after the short residency. The production switch stayed off.

|Model|Reported resident bytes|Load seconds|Wall seconds|Prompt tokens/s|Generated tokens/s|
|---|---:|---:|---:|---:|---:|
|Qwen3.5 4B|3,571,344,997|3.766|4.217|332.798|177.122|
|Qwen3.5 9B|6,030,895,349|6.334|6.949|357.011|120.641|

Load alone took 89% and 91% of these short calls. The 4B generated 46.8% faster here. Two cold observations do not establish warm latency, code quality, simultaneous fit or a speed distribution. The only two existing gap rows were for different profiles on different runs. See [the earlier 48 repair observations](LOCAL_EVAL.md) and [historical delivery costs](run-batch-ab.md).

### Comparable scripted dispatch at width three

Using scripts/sampo_trial.py --width 3 --count 100 --batch 25 in a disposable checkout, each batch exercises Sampo's CLI with a scripted worker, independent Git readback, one deliberate failing check then a verified repair per ID. The trial includes setup and readback. It does not measure real coding or token consumption.

|Revision|Verified|Retries / stalls / unmatched launches|Runner seconds by batch|Total seconds|
|---|---:|---|---|---:|
|f4faf3cb96|100/100|0 / 0 / 0|29.365, 28.873, 27.860, 26.075|130.538|
|a4a87695e6|100/100|0 / 0 / 0|32.435, 29.498, 28.210, 28.322|135.087|

The second run took 4.549 seconds longer, 3.5%. Two other test runs were active during it. No causal conclusion about throughput follows from one pair under varying load. Both used ordinary dispatch. The opt-in shared builder was off.

## December 16 UTC · Coverage, repeated work and CPU on fa388631ec

I overlaid only the diagnostic reader on a716bd2a13 and compared the exact same 3,641 open Sampo IDs and acceptance positions. The earlier queue plus inbox population of 1,499 omits 928 planned, 759 captured, 156 active, 132 blocked, 118 deferred and 49 verifying briefs. It includes neither every member of a batch nor every claim held by a suspended worker.

|Diagnostic|Before|After|
|---|---:|---:|
|Open IDs with all checks selectable|566|611|
|Some / none selectable, excluding empty|315 / 820|310 / 780|
|IDs without acceptance rows|1,940|1,940|
|Selected / unresolved / unsupported requests|2,243 / 1,502 / 2,770|2,365 / 1,380 / 2,770|
|Missing module requests / IDs|759 / 314|637 / 267|
|Matched / unique / repeated methods|333,905 / 23,152 / 310,753|335,064 / 23,372 / 311,692|
|Queue plus inbox selected / unresolved|684 / 456|742 / 398|
|Queue plus inbox missing module requests / IDs|319 / 47|261 / 42|
|Queue plus inbox fully selectable IDs|177|182|

All 122 status changes on 54 IDs went from unresolved to selected. The original queue plus inbox accounts for 58 changes on 11 IDs. Across the full population, 1,098 matches reduce to 379 distinct tests, saving 719 duplicate selections (65.5%). The combined selection includes all 379. Other changes in the number of matches come from additional tests under previously known names. Of 2,304 distinct requests, discovery found no valid selections rejected by the missing-module check.

|Batched brief|Before|After|
|---|---:|---:|
|T-6774|2/6|6/6|
|T-6775|0/8|8/8|
|T-6776|2/8|8/8|
|T-6777|2/9|9/9|
|T-6778|4/8|8/8|
|T-6785|1/8|8/8|
|T-6786|6/8|8/8|

T-4317 has eight named checks available and one additional requirement in prose. These counts describe discovery. They cannot close a task. In particular, T-5111 still needs the broader post-hook import separation and T-5101 has only the narrow proven subset. T-5104 uses recorded failure SHAs and the current selector, templates and available cache. It cannot reconstruct historical graph or task metadata. Missing inputs remain indeterminate.

### Execution and latency

Each scripted trial uses `scripts/sampo_trial.py`, 25 tasks per batch, width three, four batches, an initially failing check, a correction and Git readback. At 3f22de291e the four worker times were 29.793, 29.211, 32.866 and 31.985 seconds. All 100 passed in 145.398 wall seconds, 7.63% longer than the earlier 135.087 s. I then alternated both builds on the same host in order ABBA BAAB to reduce load drift.

|Build|Readback|Runner time|Wall time|Retries / stalls / unmatched|
|---|---:|---:|---:|---:|
|A a716bd2a13|100/100|118.558 s|138.283 s|0 / 0 / 0|
|B 70a36a1ed6|100/100|121.497 s|139.079 s|0 / 0 / 0|

Runner time rose 2.48% and wall time rose 0.58%. This pair predates the final council and hand-off work. There is no demonstrated pipeline speedup. Workers are scripted, model token use is inapplicable, and the diagnostic never runs the held production service.

### Hook costs

The warm in-process Grep path now decodes the same payload once instead of four times. The 1 MiB measurement went from 1.8341 ms to 0.5560 ms (69.7% lower). At 512 bytes it went from 0.1346 ms to 0.1239 ms (7.9% lower). Instrumentation is included. The earlier budget window measured a 3.09×, 2.15× and 3.37× ratio to bare Python for pre-Bash, post-Read and post-Bash. The respective caps are 8×, 6× and 8×.

On fa388631ec I compiled the release binary offline and interleaved one warmup and nine measured runs of each path in a disposable checkout. Median CPU for pre-Read was 28.146 ms via Python, 0.637 ms via the binary alone and 4.635 ms via the guarded launcher. The checked launcher used 83.5% less CPU than Python for this request. Pre-Bash fell back to Python and cost 46.354 ms versus Python's 40.222 ms. Post-Read, Bash, Grep and Glob cost 30.829, 48.268, 28.677 and 28.285 ms. All 20 parity and decision tests passed. These compare execution paths on the same revision. The ledger's projected 3 ms native port cost remains hypothetical.

|Live metric|Last complete production day|After the changes|
|---|---:|---|
|Completed and verified IDs/day|10|No new live day|
|Recorded step p50 / p95|111 / 96,773 ms|Suspended|
|Tokens per done / per verified ID|7,097,751 / 26,261,679|No live denominator|
|Explicit tool error / readmission rate|0.76% / 44.6%|No live denominator|
|Distinct stalled tasks|11|No new live session|

The local council trial measures calls on static cases separately. A vote, a selected method, a commit and a verified production delivery are different units.

### Final unattended CLI exercise on b6c7f873da

At width three, all 200 scripted tasks passed in 270.432 seconds across eight new fixtures of 25 each. The first 100 took 135.444 seconds versus 135.087 s at a4a87695e6 (+0.26%). Each batch peaked at three workers. Runner seconds were 30.164, 29.818, 28.771, 29.195, 29.062, 30.882, 29.989 and 29.606 (237.487 total). Every task recorded the expected failing command, passed it after correction and had the correct file contents at Git HEAD. Each batch recorded zero retries, stalls, unmatched launches and final blocks. The 500 executions across this pass include older controls and repeated fixture inputs. They cannot be added to the live throughput counter.

## December 16 UTC · Measured checks and branch recovery through 5b78538982

Production is still held. The right column is reserved for new production measurements.

|Metric|Last complete day before the hold|After this repair|
|---|---:|---|
|Completed and independently verified per day|10|No live day|
|Step p50 / p95|111 / 96,773 ms|No live steps|
|Tokens per completed task / per verified ID|7,097,751 / 26,261,679|No new denominator|
|Explicit tool error / readmission rate|0.76% / 44.6%|No new denominator|
|Distinct stalls|11|No new session|

### What the queue can now verify

Same read-only Sampo snapshot and runner selection rules as the prior scan. The baseline is the c1d503d33e task selection from the preceding repair. I compared by ID and acceptance position against faa229abc6. The changes since then affect the map and the diagnostic interface. Neither changes which tests exist.

|Scope and unit|Before|After|
|---|---:|---:|
|All open IDs|3,641|3,641|
|Fully selectable IDs|611|650|
|Selected acceptance positions|2,365|2,470|
|Unresolved named positions|1,380|1,275|
|Positions missing a test module|637|532|
|IDs with a missing module|267|223|
|Unsupported positions / IDs with no rows|2,770 / 1,940|2,770 / 1,940|
|Queue plus inbox IDs|1,499|1,499|
|Fully selectable in that subset|182|185|
|Selected in that subset|742|795|
|Unresolved named in that subset|398|345|
|Missing-module positions / affected IDs in that subset|261 / 42|208 / 39|
|Unsupported positions / IDs with no rows in that subset|421 / 1,107|421 / 1,107|

105 newly selected checks on 53 briefs match 1,099 methods with 348 distinct names. The ordinary queue and inbox account for 53 of these positions on 11 briefs. Every previously selected acceptance position still selects. One method name in 18 existing selections changed. ProjectTestPattern now checks both builder and resolver policies when a project supplies no test profile. The prior assertion expected an unrestricted builder shell. All other earlier method IDs remained selected. Full selection measures discovery only.

|Sampo batch|Before|After|
|---|---:|---:|
|T-6772|3/8|8/8|
|T-6773|4/8|8/8|
|T-6787|3/8|8/8|
|T-6728|6/31|17/31|
|T-6780|0/8|6/8|
|T-6781|0/8|6/8|
|T-6789|0/8|4/8|

### Selecting a batch in one pass

I compared an all-open scan followed by extraction with explicit selection on the same isolated snapshot and build. The outputs for T-6772, T-6773 and T-6787 were identical. All-open took 8.474 seconds and emitted 30,687,178 bytes. Selecting only those three IDs with `--require-all` took 1.617 seconds and emitted 31,946 bytes. This single observation saved 6.857 seconds (80.9%) of selection time. It does not measure test execution. The 24 checks have 23 distinct requests, 356 matches and 313 distinct methods. A combined run eliminates 43 repeated method selections. Mixing T-6728 with T-6772 returned exit 2 before the runner could launch.

The unrestricted open scan at faa229abc6 took 8.19 seconds and found 23,635 distinct methods behind 336,695 matches. Shared execution preserves exact names. The individual commands, deadlines and all non-runner checks remain obligations before closure. A combined diagnostic cannot grant task credit.

### Implementation measurements

* Two lanes with valid green tips and one intervening trunk change ran four front modules, including two required rule modules. Repeating the two private modules would have cost six. An empty intersection started no suite in front. A red outside predicted coverage was still caught, reverted to the exact parent tree and denied a release pass.
* In the three-merge attribution fixture, one confirmed candidate took zero bisection calls instead of one. The test still runs the failure at that merge and on its parent. Missing reach, ambiguous ownership and incorrect attribution still invoke the search.
* The busy writer now has three attempts within one 300-second window. It cannot multiply twelve 300-second waits or replay a callback that already ran. This is a bound. The live wait distribution is unknown.
* The Board adapter on 120 rows per part and 40 children per large task took 36.2 ms cold, then 3.29 ms median and 3.81 ms maximum over 20 warm calls. The idle panel case needed 36 rasterizations for 144 coordinates by reusing identical views. The exhaustive matrix took 259 seconds on four fixture shapes. The 22-second regression subset uses fewer terminal combinations. The times do not establish an equivalent-work speedup. The web view does not yet serve this adapter.
* At 09:56 UTC, 235 held processes used 6,572.7 MiB private. Available host memory was 20,586.1 MiB. GPU use was 805 / 16,303 MiB at 4% utilization. The ongoing checks made no new model requests. These measurements do not support increasing live model concurrency.

### Trial on 5b78538982 and targeted verification through 03ce35985d

The same eight independent CLI fixtures of 25 tasks at width three finished in 305.968 seconds, up 35.536 seconds (13.1%) from 270.432 at b6c7f873da. Other suites and native compilation ran during the measurement. The timing difference cannot be attributed to this code alone. The first 100 took 160.423 seconds. The eight runner times were 35.800, 43.908, 32.100, 29.487, 34.160, 30.218, 29.749 and 30.118 seconds. Each batch reached three workers. All 200 tasks produced the expected failing check and successful correction, then passed independent readback at the committed revision. There were zero retries, stalls, unmatched launches, false completions or final blocks. These were scripted workers with no model tokens. This does not measure live task throughput, model quality or step latency.

* Before 0a7e7d9ca5 a failed route removed the instructions for the next attempt. The reproduction failed with an absent resume reason. In the repaired pool, one stopped launch retains its reason and timeout after the retry cap. Two successful launches clear both. All seven focused checks and 153 tests across 20 classes passed.
* Before ad2d14e10d a different post-merge command left one of two required commands unrecorded. Both are now scheduled. Before 03ce35985d the release lookup returned no usable revision after all three commands succeeded. The new fixture proves one full suite, one front check and one additional check suffice for the same tree. Malformed, missing, expired or foreign supplemental evidence cannot supply the missing gate. The combined run passed 134 tests across 18 classes in 85.0 seconds.
* A fresh offline native build tested 76 cases, with 73 passes and three skips. The updated Python source digest covers the fallback copy budget, and a new test exercises the actual native delegation on an unwritable default. Two separately failing shell checks use a child process's own command line. Both passed unchanged in an isolated PID namespace that allows this read.

## December 16 UTC · Cold checks and repeated work after 1c597cb919

**Scope.** The production baseline still stands. On the last complete day there were 10 verified IDs, p50/p95 step times of 111/96,773 ms, 7,097,751 tokens per completed task (26,261,679 per verified ID), 0.76% tool error, 44.6% readmission and 11 distinct stalls. The processes have been suspended throughout these changes. There is no live after period. The values below measure components in local isolated fixtures. They cannot be extrapolated to production tasks per day.

|Measurement|Before|After|Scope|
|---|---:|---:|---|
|Brief stats per warm guard|3,621|121|3,500 briefs with 121 active, including the focused one|
|Guard p50 / p95|39.038 / 49.881 ms|0.725 / 1.027 ms|20 warm calls to the guard context reader, nearest rank p95|
|Merge scans from one next command|4|1|Foreground plus three checks, with a separate zero-minute capacity read in both cases|
|Folder walks from one live snapshot plus machine view|12|2|test_live.IdleCost, no duplicate parse and both views invalidate on a save|
|Forced snapshot plus machine rebuild, median thread CPU|133.698 ms|50.206 ms|Six repetitions after cold load on 3,500 synthetic tasks with task stat instrumentation|
|Cold CPU / task stat calls|983.223 ms / 52,513|799.313 ms / 14,002|One observation each, includes a first build|
|Warm immediate cache hit|0.001 ms|0.074 ms|Median of last ten reads, now checks registry and folder changes|
|One idle visible client over 60 seconds|104 ticks, 0.01733 cores|84 ticks, 0.01400 cores|32 state events including warm-up and 12 machine polls each, down 19.2%|
|Hidden client after one machine request|EventSource open, second poll|EventSource closed, no second poll|Real Chromium over 5.2 seconds, then one immediate reconnect|

* The guard reproduction used test_hooks.ActiveIndexNoStat.fill(3500, 120) and settle. Both the metadata reader and the rebuilt active file must carry the current version. At 94af239313 repeated scans fell 96.7% and median time fell 98.1%. Recent and malformed records still require checks.
* The CLI reproduction in test_next.NextBudget exercised the actual command with lane hints and counted calls. An invocation of selfcheck can also start without a foreground result. The first successful scan feeds landing_rate, orphaned_lanes and waiting_long. A read failure leaves the next check free to retry. Neither active mutations nor a different quiet period reuse this answer. 93 tests passed in 37.9 seconds.
* For T-3811 the open-tab measurement used test_live.Serve with one focused task and 3,499 additional fixture files in an isolated project. A cookie-authenticated loopback client held the stream and polled every five seconds. CPU ticks in /proc/self/stat include the client and server in this fixture. Compare d12b510a7e and a42fb1d2d6. This meets the 0.02-core target here. The earlier estimate of 0.19 cores came from another workload. The largest cold self-time in both profiles was stat, 132 ms then 47 ms. The old listing generator took 42 ms, followed by dictionary access at 27 ms. Afterward _read_brief and copying were next at 26 and 22 ms. This profile used the ActiveIndexNoStat fixture with 3,500 tasks and no other lanes. A stream still refreshes off the separate frame stamp. An external in-place edit may need the cache to expire.
* On 5b519be3e1 a seeded T-4338 store with 250,000 candidate and 250,000 decision rows took 1.24 s cold. After 100 new candidates and 100 decision appends, the next status read took 0.44 s. The counter in test_moons_store.Store.counted measured 78,394 source bytes against 154,825,019 before appending, or 0.051%. It excludes index IO. Status, pace and survivors agreed with the full read. On 20,000 seeded 64-dimensional vectors the agent measured 1,125.27 comparisons per query on average (815–1,390) and found the exact nearest for 119 of 119 above-threshold results among 120 queries. That 94.37% reduction excludes indexing and pool filtering. Approximate search can miss a match on other data.

**Cold regression census.** The already-running suite for 2c0028479d finished after 11,475.9 s wall and 19,220.4 CPU seconds on two workers. It reported 33,060 tests across 5,048 classes and 5,456 jobs, 28 failing classes and seven seconds of aggregate slot waits. A long verification queue can persist even when workers hardly wait for slots. Rechecking the native cases outside the user namespace separated a fallback digest issue from two child process reads denied by that environment. Those two passed unchanged with an isolated PID namespace. The fallback checks now pass in the offline native fixture. The first integration pass here found two more failing classes in 753 tests. Rechecks caught both sides of the map rule and the exact paths of the release fixtures. The release doctor expects the qualified internal name, while the public bullet list is restricted to top-level modules and shims. Keep the original failures in this record. Focused reruns never constitute a green cold suite on another revision.

**Coverage.** Compare the same 3,641 open Sampo IDs and 1,499 queue or inbox IDs at 5b78538982 and f3d477f4e5. Each position is one criterion. Whole-command discovery refuses a single unresolved selector or filter. The counts overlap across scopes.

|Scope|Selected before → after|Unresolved|Unsupported|Fully selectable IDs|Empty IDs|
|---|---:|---:|---:|---:|---:|
|All open|2,470 → 2,574|1,275 → 1,182|2,770 → 2,759|650 → 685|1,940|
|Queue and open inbox|795 → 848|345 → 293|421 → 420|185 → 189|1,107|

Of 104 positions newly selectable on 52 IDs, 96 were unresolved and eight previously unsupported. Another three became diagnosable but unresolved. No previously selected position was lost. Across all open tasks there were 338,451 method matches for 23,793 unique methods. The queue and inbox gained 53 positions on 12 IDs. Missing modules explain 438 remaining unresolved positions across the wider scope and 158 in the queue and inbox.

* At 53515e0568 with the review overlay, 20 newly fully selectable briefs selected 447 methods including repeats. All 289 distinct methods passed in 89.7 seconds under the lower priority. At 8fbb53566d another 11 selected 259 including repeats and 235 passed in 56.9 seconds. These are two separate runs. The three 8-position batches are T-6782, T-6789 and T-6796. T-6734 has 28 selected positions and two unsupported. A full selection does not prove every sentence of a contract. T-5300, for instance, names a test that used to omit some template paths.
* With a direct hook and an unused candidate in one offline checkout, the agent measured 20.734 CPU seconds for a full graph and 18.386 after scope reuse. Both reported 2,076 rows and no skips. The narrower proofs took 1.155 s for the direct hook, 2.781 for wired.safe_gaps and 3.592 for core.task_diff. The unused case required the full fallback and took 20.581. The agent ran 79 combined tests and 20 gate tests including refusal, actual connection and success. Repeated counts are not additive.
* There are 1,577 captured, 1,531 planned, 234 active, 49 verifying, 132 blocked and 118 deferred entries on the snapshot. Of 132 blocked, 40 have been blocked for at least 168 hours. T-3518's historical count of 19 does not identify the current set. The two cited examples are different today. T-0418 was archived as dropped, and T-0352 needs external release work outside this mission. Table ages are measured to the second before rounding.

## December 16 UTC · Admission, handoff and receipt measurements through e4e0d625f5

The same 3,641 open Sampo briefs and same 1,499 queue and inbox IDs were read from a read-only mount. The application and Claude remained suspended. The unit below is a position in an acceptance list, even when two positions name the same method.

|Scope|Named positions|Unresolved|Of which missing module|Unsupported|All positions selectable|No positions|
|---|---:|---:|---:|---:|---:|---:|
|Open at 581496d927|2,574|1,182|438|2,759|685|1,940|
|Open at e4e0d625f5|2,648|1,108|373|2,759|701|1,940|
|Queue and inbox at 581496d927|848|293|158|420|189|1,107|
|Queue and inbox at e4e0d625f5|898|243|114|420|190|1,107|

There were 74 additional named positions on 29 open tasks, including 50 positions on ten queue or inbox tasks. No position lost its selection. Every newly complete selection needs its own result and current contract evidence. 314 open briefs have partial coverage and 686 have acceptance rows but no supported selection.

|Measurement|Before|After|
|---|---:|---:|
|Last complete live day, verified tasks/day|10|No new production interval|
|Live step p50 / p95|111 / 96,773 ms|No production steps|
|Live tokens per completed task|7,097,751|No production completions|
|Live tool error / readmission|0.76% / 44.6%|No new live rate|
|Live stalled IDs|11|No live window|
|Fixture, 3,500 reversed dependencies, CPU|1,140.20 ms|7.40 ms|
|Same fixture, forward order|6.60 ms|7.63 ms|
|Benchmark preparation launches|27|3|
|Median CPU for preparation, three samples|3,442 ms|1,567 ms|
|Median wall for preparation|4,236 ms|1,801 ms|
|History reads per eligible route|3|1|
|Ordinary and express slot reads to choose a priority task at capacity|2|1|
|Committed plugin scans over 120 unchanged polls|120|1|
|T-5646 scripted limit followed by a verified local close credited to the handoff|0 of 1|1 of 1|

The seven days ending December 16 at 10:51 UTC contained 15 land_train rows, zero with express IDs. The eight available acceptance timestamps across all lanes gave median 16,133.95 s and maximum 95,094.44 s from acceptance to landing. Neither is a priority-specific measure. A measured zero requires explicit priority metadata. The cold tests for express scheduling distinguish gated and live queue policy.

The 2,979-test diagnostic at f3d477f4e5 took 1,108.4 s on two workers and exposed three failures. The model reader audit expected the former singular reader. The local handoff wrote a strong close under a task mailbox name while its supervisor looked for the unique run ID. The focused reruns passed, including a negative case with unrelated evidence. A separate three-worker check at 905c08aab5 plus the two new index entries combines the 190 fully selectable queue and inbox IDs with overlapping open tasks. Its 457 briefs select 119,560 method occurrences, 13,377 distinct methods. Rediscovery confirmed the same set from 1,900 selectors. It is still running at this checkpoint. Individual deadlines and non-test criteria need independent verification.

## December 16 UTC · Combined queue diagnostics and focused repairs

The maintenance hold remained in place. No new live workload was admitted. The original complete production day remains the comparison point. The new values below concern isolated verification, with no conversion from test count to tasks per day.

|Production measure|Before|After repairs|
|---|---:|---|
|Independently verified completions per day|10|No observed day|
|Step latency p50 / p95|111 / 96,773 ms|No new steps|
|Tokens per completed / independently verified task|7,097,751 / 26,261,679|No new completions|
|Tool error / readmission|0.76% / 44.6%|No new rate|
|Distinct stalled tasks|11|No live observation|

**Same Sampo cohort.** scripts/sampo_queue_checks.py ran with an isolated copy of the code and read-only project metadata. Comparing the e4e0d625f5 and ed5d516b5b selections including the then-pending UI test paths and pause fix found the following. All 138 changes were from unresolved to selected. A brief with a full selection still needs actual results, current ownership and any separate acceptance checks.

|Measure|Earlier|Later|
|---|---:|---:|
|Named positions selected across 3,641 open IDs|2,648|2,786|
|Unresolved positions across open IDs|1,108|970|
|Open IDs with all checks selectable|701|733|
|Selected positions in the 1,499 queue and inbox IDs|898|992|
|Unresolved positions there|243|149|
|Of those, missing modules|114|74|
|IDs there with every check selectable|190|198|

The remaining queue includes 420 unsupported positions and 1,107 IDs without acceptance rows. Counts of positions and counts of tasks have different denominators. No broadening of the shell-command allowlist was used.

**Shared run.** The combined 905c08aab5 diagnostic described above finished 13,377 methods in 3,837.8 s with 8,997.8 CPU seconds across three workers. It avoided 106,183 repeated method requests out of 119,560. Eleven classes failed. Counting every requesting brief for each failed class implicated 97 of 457 briefs, including 40 of the 190 queue and inbox IDs. Some share several classes. In particular, 77 requested EnvClassified and 75 requested LeftOut. The isolated run made 116,746 Git and 36,478 Sampo process starts. No model ran. The subsequent 49 tests over all eleven failed classes plus the home documentation check passed in 33.6 s on the tree committed through eaf156b3d1. This is a focused rerun.

**Additional coverage.** On d1aa45240b, the 32 newly selectable open briefs plus 26 whose checks were fully covered requested 4,874 methods. A verified union of 1,330 methods from 266 selectors took 246.0 s and 505.4 CPU seconds. Nine of 58 briefs depended on three failing classes. The option guard omitted the screenshot command and the environment-name audit could not recognize one symbolic constant. Both checks passed in a 58-test group. A separate Python ownership assertion failed under the isolated user namespace where UID 0 appeared as 65534. The exact assertion passed on the host with a private temporary home and no network request. The guard still refuses an untrusted interpreter.

**Smaller experiments.** One named pilot reads one brief instead of scanning the task folder. A Board request under a planted ten-second delay returned in under two seconds versus 10.1775 s synchronously, and the data arrived later. Local stamped diagnostics used zero new Python runners instead of three across the train, release and postmerge cases. Locating a red merge now uses two diagnostic executions instead of three, retaining an independent pre-revert check. An affected run with a timed-out mod invoked the Python suite once, the mod twice and the shape check once. The fixture with 1,114 unfinished classes now reports 18 of 1,132 ran. It previously reported 1,132 of 2,246. The default shared verification pool on a 16-CPU fixture reserves two cores, and respects an eight-CPU quota. On the host at 12:16 UTC, 235 held processes used 6,572.7 MiB private memory and 21,110.9 MiB was available.

## December 16 UTC · Failure retries and current queue coverage through f8acca1d7d

The same 1,499 Sampo queue and inbox IDs and 3,641 open Sampo briefs were read privately. No owner, status, session, model or timer was changed. Each check position is a brief criterion. Multiple positions and briefs can point at a single test.

|Scope|Measure|ed5d516b5b|15afef22d2|f8acca1d7d|
|---|---|---:|---:|---:|
|Queue and inbox|Runnable positions|992|1,037|1,051|
|Queue and inbox|Unresolved|149|104|90|
|Queue and inbox|Missing module|74|54|44|
|Queue and inbox|All named checks selectable|198|204|207|
|All open|Runnable positions|2,786|2,842|2,861|
|All open|Unresolved|970|914|895|
|All open|All named checks selectable|733|747|753|

The last selection had 346,783 requested test matches, 24,299 distinct methods and 322,484 repetitions. It took 9.7 seconds to discover the tests. 420 queue or inbox criteria remain unsupported in the diagnostic. 1,107 briefs in this cohort have no acceptance rows. The selection is a coverage measurement. A matching test name alone cannot establish that all work, ownership, deadlines, independent review or live evidence requirements have been satisfied.

|Production metric|Before maintenance|After f8acca1d7d|
|---|---:|---|
|Verified tasks per day|10|Held, no new day|
|Agent step p50 / p95|111 / 96,773 ms|No new steps|
|Tokens per completed task|7,097,751|No new completion|
|Tokens per independently verified task|26,261,679|No new verification|
|Tool error / readmission rate|0.76% / 44.6%|No new rate|
|Distinct stalled IDs|11|No new run|

**Failure replay.** On 0f284d2cd2 with the change committed as 6d8e548399, all 457 previously selected briefs still resolved. Discovery now produced 121,484 requests and 13,504 methods versus 13,377 in the earlier run. The complete log identified eleven failed classes on 97 briefs. They represented 533 requests for 47 current methods. All 47 passed in 20.8 s, 37.2 CPU seconds with two workers. That is 99.65% fewer methods than the fresh full selection. It measures the scope of a targeted rerun. No pass is implied for added or unselected methods.

**Shared checks.** At 15afef22d2 with catalog updates, 14 additional fully selectable briefs and three more covered by their union requested 122 methods, with no per-command deadline. The runner independently rediscovered all 90 unique methods in 31 classes and passed all 90 in 45.5 s using 70.1 CPU seconds. This avoided 32 duplicate invocations. A second diagnostic on f8acca1d7d covered 15 briefs requesting 1,924 methods with no individual deadlines. It matched all 532 unique methods and passed them in 171.4 s using 312.3 CPU seconds. The two cohorts together saved 1,424 of 2,046 invocations (69.6%).

**Measured component effects.** The planner selected the same ordered files in 500 randomized comparisons. On 100,500 synthetic file names with a 1,000-file limit, five trials gave median ranking CPU 25.45 → 8.12 ms and peak traced allocation 16,102,442 → 101,425 bytes. These are function measurements. The capture deadline fixture removed an extra model decision when the original budget was already spent. A repeated multi-check failure took two further provider calls instead of five and six check executions instead of twelve, still reporting failure. Fixture outputs with 400 JSON items or 5,000 log lines shrank at least 80% on the eligible route. No live spend, production latency or token savings were inferred.

## December 16 UTC · Shared verification and report memory through 9b01d18225

|Production measure|Before maintenance|After integration|
|---|---:|---|
|Verified tasks per day|10|No new active day|
|Agent step p50 / p95|111 / 96,773 ms|No new steps|
|Tokens per completed / independently verified task|7,097,751 / 26,261,679|No new closes|
|Tool error / readmission|0.76% / 44.6%|No new rate|
|Stalled task IDs|11|Held|

**Fixed snapshot.** All 3,641 open Sampo briefs, including the 1,499 queue and inbox IDs, were read without taking claims. From f8acca1d7d to 41558ee40a, selected acceptance positions increased from 2,861 to 2,901 for all open work and from 1,051 to 1,085 for queue and inbox. Fully selectable briefs grew from 753 to 772 and 207 to 221 respectively. The intermediate queue selections were 1,063, 1,078 and 1,083. The last scan still found 56 unresolved positions, including 36 missing-module positions, and 420 unsupported positions. There are 1,107 queue or inbox briefs without acceptance rows. No unsupported command was executed. The later change to the busy-lock cap postdates the scan.

**Actual execution.** A first 21-brief run on 17c54ae265 failed 11 of 2,142 checks. Two fixtures still registered a synthetic process without a start time, four Git commits assumed the user's global identity, and five real Chromium tests searched the fixture's empty home. The process regression also affected three other tests. The three failing classes then passed 29/29. On e3701fc311 the enlarged 26-brief selection matched and passed 2,187 distinct tests in 292 jobs with three workers, 712.2 seconds elapsed and 1,418.0 seconds CPU. That is 3,909 fewer invocations than 6,096 requested, or 64.1%. All those rows lacked individual deadlines. The slowest class took 292 seconds. This measures shared testing and gives no task credit. A separate one-worker T-13599 run passed 229 checks in 372.8 seconds, missing the 300-second target by 72.8 seconds.

**Replay cost.** Six alternating fresh Python processes compared c87549e358 and the streaming implementation of 9fe2ecb2f1 at a fixed cutoff of 2026-12-16 13:13:41 UTC. They read the same Sampo state mounted read-only, with private homes and no network. All returned identical replay reports. The previous path loaded 14,549 briefs and 184,341 ledger events, including 139,156 touches. The new path reads the current status only after the proof stream has eliminated unverified candidates.

|Median of three per revision|Before|After|Reduction|
|---|---:|---:|---:|
|Report wall time|3.022 s|1.600 s|47.1%|
|Report CPU time|2.938 s|1.581 s|46.2%|
|Peak RSS|617,384 KiB|81,012 KiB|86.9%|

The 28-day replay found 27 surviving verified closes. None had a recorded first pointer decision or complete matched token and timing data. This is a distinct window and evidence rule from the production baseline. No hit rate or causal model effect is available.

**Other measurements.** Three fresh processes per rule-index mode gave median CPU 557.9 → 476.3 ms for the ordinary index and 1,108.7 → 493.4 ms for the complete check. Peak RSS increased from 106,140 to 118,792 KiB. Repeated parsing fell from 45 reads across 12 modules plus two separate runner reads to 13 reads of 13 modules. The temporary cache holds two trees per call. Five alternating synthetic prefetch trials per width with eight 50 ms holds gave median 400.83 ms at width one and 100.91 ms at width four. This excludes actual lane checks.

For 705 synthetic open lanes, stop discovery went from 705 tail reads and 704 full queries to one of each. For 13 candidate causes, 13 plus 13 became one plus one. Scorecard loads fell from three to one. For 200,000 synthetic historical events, seven warm indexed builder comparisons used median 32.96 → 26.93 ms CPU and one ledger read instead of two. Cold indexing used 272.58 → 270.57 ms. Synthetic immediate lock timeouts reached 530 attempts with only a time bound. The tighter limit stops after three attempts with 0.2 and 0.4 second sleeps.

## December 16 UTC · Bounded verification through c865bf0f37

Claude and the production runner remained held throughout this interval. No production denominator advanced.

|Production measure|Before maintenance|After this pass|
|---|---|---|
|Distinct independently verified tasks/day|10|No new production day|
|Agent step p50 / p95|111 / 96,773 ms|No new steps|
|Tokens per completion / independently verified task|7,097,751 / 26,261,679|No new completions|
|Tool error rate / readmission rate|0.76% / 44.6%|No new production attempts|
|Stalled tasks|11|No live reassessment|

### Timed tests and overlap

* The same six selections from T-13599 ran with one worker in isolated homes. At a 900-second ceiling the 229 tests fell from 372.8 to 218.4 seconds (41.4% less elapsed time), and CPU fell from 243.5 to 137.4 seconds. Reuse requires the exact approved fixture shim. Separate five-minute trials passed all 229 in 232.8 seconds at 9cc19bbcb2 and 230.5 seconds at f87db1c1ed. The final candidate c865bf0f37 passed the 229 in 199.6 seconds (133.1 CPU seconds). It and f87db1c1ed used the literal command with SAMPO_SLOTS=1. Concurrent diagnostics vary, so these are observations, not distributions.
* At f87db1c1ed, 31 open briefs asked for 1,119 methods. One verified selection of 433 passed in 155.3 seconds, 254.7 CPU seconds. At 0915fcadc8, 69 queue and inbox briefs asked for 893. All 495 distinct methods passed in 205.3 seconds, 702.6 CPU seconds including a browser gallery. These runs omitted 686 and 398 redundant invocations respectively. Four briefs overlapped. Across the two different revisions there were 96 distinct briefs, 2,012 requests and 928 executed methods. This saved 53.9% of invocations. It does not estimate saved wall time, establish task completion or reuse a pass on changed code.
* The earlier hook and inventory diagnostic at 5742830022 finished with 1,039 of 1,039 passing in 490.5 seconds, 860.4 CPU seconds. It covered omitted suites from a 2,877-method selection spanning multiple revisions. The final test runner and self-check diagnostic on ecb8f6c9f2 passed 261 tests in 181.6 seconds, 114.8 CPU seconds.
* The 106 rows on T-10786 reduced to 13 distinct commands. Eleven source checks covered 104 rows. The dependency command succeeded with a read-only snapshot copied into an isolated project. The site features suite ran within a 59-test group covering the shell, motion, browser layout, saved output and design checks. All passed. The planning request still has a dependency and no task was closed.

### Discovery and cost

|Same Sampo snapshot|41558ee40a|c865bf0f37|
|---|---:|---:|
|Queue and inbox briefs|1,499|1,499|
|All acceptance rows resolve to named tests|221|231|
|Selected / unresolved / unsupported positions|1,085 / 56 / 420|1,101 / 40 / 420|
|Missing-module indications|36|26|
|No acceptance rows|1,107|1,107|
|Open briefs with complete named selections, of 3,641|772|789|
|Open selected / unresolved / unsupported positions|2,901 / 855 / 2,759|2,936 / 820 / 2,759|

Unchanged and unrecognized commands still matter. For example, a source check can pass in isolation while the named runner planner continues to classify it as unsupported. An all-open packing experiment at f87db1c1ed selected 66, 187 and 367 briefs at caps of 100, 500 and 2,000 methods. The middle selection represents 1,817 requests. These were planning measurements only for the full open scope. Grouping took 62–65 ms after discovery on this snapshot.

### Isolated cause measurements

* A synthetic 10,000-failure log (607,780 bytes) took 24.9485 → 0.1783 CPU seconds to explain in the comparison at a886a254bd. All cause rows hashed identically. The deterministic missing-name test reduces 512 searches to one. The combined tree retains separate terminal sanitization. This is a diagnostic throughput measurement, not a 140× application speedup.
* The old schedule added 13 stale split samples of 781 seconds even after a measured 0.37-second class pass. The test runner now retires these estimates only for a complete passing class. A 1.04-second gate and 2.8-second merge used to register as zero. The new record shows 1.0 and 2.8 seconds, with 19.0 seconds outside the gate in a 20-second example.
* One explicit cost report read 26,522 synthetic lead replies in 0.141 CPU seconds, with 1,078 unrelated subagent files. Zero recorded waste no longer implies zero measured turns. In the shadow comparisons, a verdict now requires a sufficient sample from one family and size. No new local or API model evaluation took place.

## December 16 UTC · Grouped requests and pipeline comparison through af9509c1a5

### Production evidence

|Metric|Last measured baseline|After maintenance changes|
|---|---:|---|
|Verified tasks per day|10|No new verified production day|
|Step p50 / p95|111 / 96,773 ms|No live sample|
|Tokens per completion / verified completion|7,097,751 / 26,261,679|No live completions|
|Tool errors / readmissions|0.76% / 44.6%|No new rate|
|Stalled tasks|11|Processes held, no new observation|

### Fixed queue snapshot and new checks

The Sampo project held 10,938 non-archived task files, including closed records. The no-lane ordered queue contained 78 active tasks with criteria, 298 planned tasks with criteria and 305 planned tasks without them. Only 116 of the latter had scopes. T-13209 had a step but no criterion. The other 304 hosts represented 1,532 distinct dropped members. Of those, 1,434 had neither criteria nor steps, 78 had both, 18 had criteria only and two had steps only.

|Measure|Before|After|
|---|---:|---:|
|Fully resolved test selectors, queue and inbox|231 / 1,499|239 / 1,499|
|Selected / unsupported / unresolved positions|1,101 / 420 / 40|1,113 / 420 / 28|
|Missing module positions among unresolved|26|21|
|All open briefs with fully resolved selectors|789 / 3,641|798 / 3,641|
|Folded IDs missing from short and full excerpts|0|0|
|Descriptions shorter than 32 characters in short / full prompts|1,049 / 138|13 / 13|
|Complete titles in short / full prompts|20 / 714|208 / 800|
|Serialized characters across short / full excerpts|66,152 / 179,958|92,314 / 203,152|
|Queue sorts per selection in the regression case|2|1|
|Cap warning scans at unchanged cap in the pool test|3|1|
|Visible candidates reported in a one-candidate fixture|5|1|
|Hidden Board drawing surfaces in Chromium|15|0|

The remaining 13 descriptions were short in the original titles. Maximum observed short and full excerpts were 863 and 1,760 characters. There are still 1,107 queue and inbox briefs without acceptance rows. A named selector is a way to run a test. It does not establish that every request is fulfilled.

### Isolated timings

Run `python3 -I plugin/tests/bench_pipeline.py --runs 3` on the trusted reference and save stdout outside the tree. Run the same command on the candidate with `--against /path/to/reference.json`. Use the identical benchmark, same host and an isolated writable checkout with no live credentials or network. Each sample builds a brief, lands three lanes, closes three separately merged lanes, verifies six task states and reads back all six files. The following are medians of three samples, in seconds, using the recovered harness for both trees.

|Stage|9e7a695e20|597901963d|Difference|
|---|---:|---:|---:|
|Create task and brief|0.2644|0.2398|9.30% faster|
|Land three lanes|4.3204|4.1323|4.35% faster|
|Close three prior merges|2.4249|2.4264|0.06% slower|

No stage crossed the 15% threshold. These are small sequential samples on a shared host. The timing check covers command overhead, not generation or code quality.

At d0d79cfb4c an unattended `python3 scripts/sampo_trial.py --width 3 --count 100 --batch 25` completed four batches in 131.205 seconds total. The runner portions took 31.225, 31.361, 28.953 and 28.710 seconds. All four peaked at three workers. All 100 deliberately failing fixtures were repaired and verified with the matching command and independent Git readback. Zero stalls, retries, unmatched launches and final blocks. The earlier 70a36a1ed6 run took 139.079 seconds. This unpaired 5.7% difference includes machine load. These scripted workers cannot establish live throughput, token cost or frontier parity.

### Grouped execution with exact test discovery

|Revision|Briefs|Requested methods|Tests run|Wall / CPU seconds|Result|
|---|---:|---:|---:|---:|---|
|49e6cf8e7e|16|1,566|835|476.0 / 764.1|Pass|
|03b31491f9|1|248|248|112.5 / 134.8|Pass|
|d308bd3057|16|1,695|673|253.4 / 483.7|Pass|

Each group rediscovered methods in its isolated checkout and required an exact selection match. The 33 brief IDs are disjoint. Test methods can overlap across revisions. Combined runs are diagnostic. The totals omit the first failed 672-test run at 06fff72704 (232.3 wall and 470.8 CPU seconds) and focused reproductions. There were no agent completions or token bills in this test comparison. The 171 recovery-script checks also passed.

## December 16 UTC · Batch ownership and recall through f888f740cf

Production remained paused throughout this comparison. At 15:11 UTC the pause manifest matched 235 suspended processes with 6,572.7 MiB private memory. The host had 20,577.9 MiB available. The RAM reading covers matched processes only.

|Production measure|Before|After local changes|
|---|---|---|
|Verified tasks/day|10|No new day|
|Step p50 / p95|111 / 96,773 ms|No live sample|
|Tokens per completion / verified task|7,097,751 / 26,261,679|No live completions|
|Tool errors / readmissions|0.76% / 44.6%|No new rate|
|Stalled tasks|11|Processes held|

### One snapshot and three different populations

* The command `sampo state --json` can reconcile open work. I copied 10,938 unarchived Sampo briefs and the fold ledger into disposable state with networking, models and background jobs disabled. Two calls before and after each returned 680 queued, 818 in the inbox, 65 blocked, 779 lanes and 114 deferred. The active task sits outside the JSON queue. The earlier selector census includes it. The first and repeat calls took 3.424 / 1.329 seconds before and 3.318 / 1.214 seconds after. Two calls do not establish a stable latency distribution.
* Of 3,108 captured or planned requests across all lanes, 1,577 were captured and 1,531 planned. There were 14 joined verdicts. The previous report counted only 305 as placed. The new one counts 1,230, including 748 captured and 177 planned records whose hosts were still open. Unfolded standalone work fell from 2,789 to 1,864 (33.17% less) with identical input files. This corrects double counting. It does not complete work. Hosts still count once. 177 host records are excluded from possible moves. The remaining 1,687 independent requests had 1,680 unique titles.
* At fb576cff6d the 1,499 queue and inbox records had 239 fully named briefs, 1,116 selected positions, 420 unsupported and 25 unresolved. At 06fff72704 these were 239, 1,113, 420 and 28. Missing-module positions fell from 21 to 18. Across all 3,641 open records, 799 had fully named checks, up from 798. T-5730 now resolves to 11 methods. T-6609 and T-6728 still have unverified criteria.

### Matched retrieval and the remaining work

I compared `recall.nearest_done` from 819439a238 against the working change committed as c454a6d5c2. Both used identical current and archived Sampo inputs, the same holdout manifest and the same interpreter inside one isolated checkout. 14,549 unique IDs included 5,472 finished briefs before holdout exclusion. For each implementation, run the 1,687-title batch three times, alternating old/new, new/old, old/new. Compare whole result maps. Also evaluate eight deterministic subsamples of 550 briefs and 110 queries. The wall and CPU columns exclude fixture preparation.

|Measure|Before|After|
|---|---:|---:|
|Median batch wall time|3.1758 s|0.4553 s|
|Median batch CPU|3.1655 s|0.4537 s|
|Matches|840|840|
|Changed results on full set or subsamples|0|0|
|Parse calls for a repeated query in a regression|12|1|
|Five-call retry allowance, two declined jobs|5 on first, 0 on second|1 on each|
|Two clipped requests in the same prefix group|4 attempts, 2 pending|2 attempts, 0 pending|
|Example writer prior attempts reported in a three-call fixture|0, 0, 0|0, 1, 2|
|Fill attempts with one budget slot left|3|1|
|Launches after companion benchmark ended on sample three, total|8|3|
|Rereads for two suppressed prompt notes|2|0|

The new matcher used 85.7% less wall and CPU time in the paired test. On that same snapshot the complete rule pass took 1.193 seconds, 1.096 process CPU seconds. It generated 1,011 standalone, 148 join, six merge and 522 possible existing-work proposals, with no partial search flags. Of those 522 citations, 120 pointed to documentation and 402 to plugin files. A citation proves a reference exists. Verification and review are still required. This diagnostic accepted no proposals and made no live writes.

A separate nine-call TaskCompleted sample gave 34.2 ms wall median, 33.7 ms CPU median and 148.5 ms wall p95. The historical 30 ms goal remains unmet. Loaded benchmark tests used stand-ins for competitors. There was no heavy load experiment, paid call or live quality comparison.

## December 16 UTC · Builder prompt and intake checks through 72f1a4f599

Same saved Sampo inputs, no managed projects. The source set contains 10,938 active-directory task files. The open subset contains 3,641 records. The combined queue and inbox selector identifies 1,499. Measurements of checks count positions in the contract, including repeats.

|Measure|Before|After|
|---|---:|---:|
|Fully named queue or inbox briefs|239|243|
|Unresolved named positions|25|16|
|Missing-module positions within those|18|15|
|Other unsupported positions|420|420|
|Records without criteria|1,107|1,107|
|Queued or inbox task text for six records with exact repeats|63,747 chars|37,393 chars|
|Task text for all 49 open records with exact repeats|581,590 chars|324,057 chars|
|T-10786 task text|22,054 chars|6,761 chars|
|T-6624 eight missing module checks, cold median|187.55 ms|0.140 ms|
|Same eight checks, warm median|53.96 ms|0.091 ms|
|Modules parsed for those checks|1,319|0|
|Invalidated or unbound open approvals mistakenly counted, fixture|3|0|
|Duplicate closure suggestions on one aliased commit, fixture|2|0|

For context sizing, sum the five fields in lanes.OWN_SECTIONS. Replace only the acceptance section with lanes._brief_criteria, assuming no prior green results. There were 1,223 repeated rows among 6,515 open acceptance rows, including 144 of 1,561 in the queue and inbox. Text decreased for 36 of the 49 affected records. Eight came below 8,000 characters, including T-8614, T-13178 and T-10786 in the combined queue. Existing evidence and other holds remain. These are input characters, not measured tokens or newly completed tasks.

For the planning comparison, replay only the eight command strings for T-6624 through core._run_py_misses. Compare 43b0480f5a to e7277b27ae in the same checkout, three runs each in alternating order. Clear _TEST_IDS before each run and record the first pass and the median of three warm passes. The eight errors matched. A separate positional-selector regression compared exact module, class, method and fragment behavior to run._named. The old planner found false matches on three cases in that fixture.

The branch comparison was anchored at 4243f62952. At 061be45d04, scripts/sampo_queue_checks.py recovered 1,125 named positions. Four briefs became fully selectable and none lost coverage. Their 52 methods had 15 in the 210-test combined run. The other 37 passed separately. T-9276, T-8386, T-8403 and T-6721 have remaining design differences listed in GAPS.md. The selection is a diagnostic. The full open inventory has 803 completely named records, 1,940 without criteria, 791 unresolved positions and 2,759 unsupported positions.

Of eight historical members of T-6624, three were already dropped. Comparing the original signed-request text portion, without the generated expansion footer, five begin with a temporary absence. The offline replay kept the original prompt and prevented both stub model calls. A message specifying an ongoing preference remains eligible. None of the old instructions was executed.

|Live outcome|Pre-maintenance|After this batch|
|---|---|---|
|Verified deliveries per day|10|No new production day|
|Step p50 and p95|111 and 96,773 ms|No live sample|
|Tokens per completion and verified delivery|7,097,751 and 26,261,679|No live completions|
|Tool error rate and readmission rate|0.76% and 44.6%|No live attempts|
|Stalled tasks|11|No new production observation|

The unattended width-three trial at 72f1a4f599 completed all 100 scripted tasks in 120.024 seconds, 8.5% less wall time than the 131.205 seconds at d0d79cfb4c. Every task failed its first fixture check, then passed after repair and independent Git readback. Zero stalls, retries, unverified completions or unmatched launches. Different host load can affect single runs. This trial has no model token cost or live delivery sample. Run `python3 scripts/sampo_trial.py --width 3 --count 100 --batch 25` in a disposable checkout. Worker times were 27.561, 27.410, 27.631 and 26.768 seconds, totaling 109.370. Peak concurrent workers were three in each batch.

## December 16 UTC · Measurements for handoff at f5a3a30873

Use the production window at the top of this file for before values. No worker was resumed and no new production rates were observed.

|Measure|Before, live Sampo|After, available evidence|
|---|---|---|
|Distinct verified completions per day|10|No live day. 500 scripted repairs verified in 689.401 seconds.|
|Step p50 and p95|111 and 96,773 ms|No live steps. Runner now records worker duration in milliseconds separately.|
|Tokens per completion and per verified task|7,097,751 and 26,261,679|No new production completions. Local inbox inference fell from 9,991 to 4,076 tokens for 32 decisions.|
|Tool error and readmission rates|0.76% and 44.6%|No new live rates. Zero scheduler retries in the successful trial.|
|Stalled tasks|11|No new live observation. Zero stalls in that trial.|

At 7da5e1233f, scripts/sampo_trial.py --width 3 --count 500 --batch 25 verified 150 in 232.823 seconds and stopped when batch seven reported 24 sessions for 25 requested. Temporary cleanup erased the ledger. At e606cfb832 a separate isolated run logged each batch count and would print missing-session diagnostics before cleanup. The same checks verified all 500 scripted repairs in twenty fresh batches of 25 at peak three. Runner time totaled 631.293 seconds. Each task deliberately failed its first proof, passed after a scripted edit and commit, and had its Git content checked independently. No model, live project, paid call or worker retry was involved. This does not explain the first short batch or establish a live rate. The first 100 took 136.924 seconds versus the previous 120.024 at 72f1a4f599, 14.1% slower under concurrent checks. [Batch measurements](trial-20261216.json) are cumulative wall time and per-batch runner time.

Among 85 merged records without a checkout, the current-audit screen admitted 70 instead of 76. Six stale records ceased to qualify. Zero were closed. Shared selection for 28 records at 8c887dc734 yielded 4,768 distinct methods from 6,086 matches. The 1,318 duplicates saved 21.7% of method selections. Nineteen classes failed in 1,578.3 seconds of wall time. A targeted run at 5a8a848dad passed 229 in 93.5 seconds. The retry covered 210 methods in those classes plus 19 additional new methods. Rediscovery counted 27 additions in total and two renamed dead-end tests. Results on different trees cannot be combined into one release receipt.

T-14392, run-cache miss share (`cachecost.py --origins`, read from the run cache, UTC days after the scratch-Git narrowing at fcbbe2b444 on 2026-12-16). Builder runs on 2026-12-20: 980 runs, 1,090,781 tests run and 350,249 cached, miss share 0.757, above the 0.5 bar, so the task stays open. The days before were 0.868 (12-19) and 0.911 (12-18). Whole-tree classes at that point: 1,398 of 5,859, by cause git 703 (7,816 s), runs-python 299, cwd 139. The first shape narrowed is `git -C DIR --git-dir=.git`, read by a folder whose own `.git` is a real repository: 142 of the git-cause classes, judged as a plain `-C` read from this change on. Re-measure one full day after it lands before closing.
