# Run batching experiment (T-13178)

**Decision on 2026-12-16 — keep batching off by default.** Historical batch lanes spent fewer builder minutes per delivered request, but the available records cannot establish the token saving or the first-attempt landing rate. No production trial has run.

## Batch hosts created

The Sampo project ledger recorded **15 distinct batch hosts from November 30 through December 12 inclusive**. Of these, three appeared after November 30. Task frontmatter gives the same totals over those dates. The ledger recorded only the member list in each batch event, so the count attributable to automatic grouping is unknown.

| UTC date in 2026 | Distinct hosts recorded that day |
| --- | ---: |
| November 26 | 268 |
| November 27 | 3 |
| November 28 | 1 |
| November 29 | 196 |
| November 30 | 12 |
| December 1 | 2 |
| December 2–11 | 0 each day |
| December 12 | 1 |
| December 13 | 17 |
| December 14 | 3 |

These counts include all creation methods. The automatic estimates in the original request cannot be reproduced from these fields. All dates above precede the implementation. There is no post-change count yet.

## Observed cost before the change

Sampo project only, November 26 through December 14 inclusive, UTC. The S-tier rows are subsets of the all-tier rows. Minutes are summed builder time across attempts, excluding review, queueing and landing.

| Cohort | Landed lanes | Credited tasks | Builder minutes | Minutes per task | Lanes with one observed builder session |
| --- | ---: | ---: | ---: | ---: | ---: |
| All batch hosts | 132 | 574 | 7,516.2 | 13.09 | 71 |
| All singles | 334 | 334 | 16,163.6 | 48.39 | 170 |
| S-tier batch hosts | 11 | 22 | 363.8 | 16.54 | 5 |
| S-tier singles | 169 | 169 | 6,390.1 | 37.81 | 99 |

For each task recorded as done, count the lane's `run_session` records through the first observed `lane_landed` event without the unverified flag. Require at least one recorded lane session. Identify hosts by a batch event or batch membership list in task frontmatter. For a host, count each distinct member with a matching `task_done_in` batch event and a current done status and `done_in` link. Exclude hosts with no such credit. Count a single task once. Divide the total minutes by the credited task count.

The 2,958 historical lane session records in this window have no token counts. A single observed session does not establish that the first landing attempt succeeded. The sample omits lanes that never landed, may miss earlier work outside the window and includes older batch policies. Only eleven measured batch hosts were S-tier. These differences make this comparison unsuitable for a causal claim.

## How to assess a future opt-in trial

`SAMPO_RUN_BATCH=1 sampo lane throughput --json` reads the last 30 minutes without starting a run. The `run_batch` field separates observed S-tier batch and single lanes. It reports input-equivalent tokens and builder minutes per measured task, counts credited deliveries, and shows how many lanes had one observed launch. Incomplete usage stays out of the cost denominator. A batch member returned to the queue earns no credit from the host.

Retain the default until a comparison of comparable workloads shows at least 20% fewer tokens per delivered task and no decrease in first-attempt landing. Include failed attempts, account for missing receipts and observe first-attempt outcomes independently. The short-window report alone cannot settle that decision. No live settings, backlog entries or research records were changed for this analysis.
