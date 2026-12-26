# Sampo lane review

## December 22 at 11:30 UTC · Returned work after the restart

At 11:30 UTC a second, stable read confirmed nine current returns
when following the recorded owner across all branch names. This
includes the five conventional returns in the [baseline](BASELINE.md).
Two have no recorded checkout. Trial merges in an isolated bare
repository found conflicts for six. The seventh tip was already
in staging. No live task state, branch or worktree changed.

| Task | Returned tip | Conflicting paths on staging | What to check before acceptance |
|---|---|---:|---|
| T-10328 | `5ec5a2f904` | 7 | Compare file-outline behavior with `183d255445` and `66400a2835` |
| T-10339 | `f80bf66355` | 1 | Retest verifying through land against `c56280ab7f` and the pending first-commit repair |
| T-10737 | `de3612e75c` | 3 | Compare the original savings with the scoped reuse in `bb407a3da4` and `53096516a6` |
| T-10739 | `2c84b698b5` | 19 | Reconcile the earlier source checks at `30fa17c23f` with batch W2-15 |
| T-6309 | `194af26143` | 11 | Review the 45 commits against the split work including `bb8e770194` |
| T-6630 | `ea4ce57b0b` | 12 | Compare the W2-16 implementation with `afcb991032` and `d8520a3918` |
| T-14555 | `4b9fe1c1de` | Already merged | Recheck the requested behavior and acceptance record on the release tree |
| T-6864 | `f2dc28e094` | No checkout | Compare the recorded work against `2eba65c143` and `d2880c67b5` before restoring a lane |
| T-8884 | `2c542c4a57` | No checkout | Inspect the fix ladder at `2df384c12b` and reconcile the original return |

The seven checkout results above use `088c992596`. They retained
the same merge classifications on `42288222d7`. T-14555 was still
outside live `1312dfac16`. Rerun `scripts/sampo_lanes.py --returned`
in read-only mode after the next join. The first scan was discarded
when the open index moved. The stable comparison is in
`coord/offline-128/metrics-1422-results/returns1424.json`.
No merge classification or matching task number proves acceptance.

### Acceptance evidence through 12:09 UTC

* **T-10328.** Line 75 of the Sampo task record reports 4,435
  matches in 902 sessions. Files changed during that run and the
  entry is marked inconclusive. Rerun the outline checks against
  the pinned implementation and verify which CLI provided the card.
* **T-10737.** Criterion two remains open. A replay of
  `python3 plugin/tests/run.py --estimate test_train test_lanes test_hooks`
  using the runner and three module sources at `d7e694348f` and
  the 12:01 UTC timing sample returned zero and estimated 6,912.5
  seconds. The target is at most 1,712 seconds. The runner counts
  the larger of whole-class and summed method history, then assigns
  the median of 2.27 seconds to 55 unknown classes. All 503 recorded
  class names matched declarations. The module estimates were
  1,401.55, 3,703.26 and 1,807.71 seconds respectively. This is a
  forecast, and `core._RUNNER_NO_RUN` excludes this option as
  execution evidence. Repeat the same selection with measured
  coverage, elapsed time, CPU and verdicts on a fixed host.
* **T-14555.** The required fixture text appeared once on
  `d7e694348f` and `4964817653` and was absent on `1312dfac16`.
  Check the complete guard corpus and the protected change review
  on the candidate tree.
* **T-6309 and T-8884.** Patch 1427 covers the mixed prompt case
  only. For the ladder policy see [the decision log](../DECISIONS.md).
  Keep the two declined criteria distinct from passing checks.

The estimate inputs, command and independent arithmetic are in
`profile-1397-results/input1432`, `estimate1432` and `lane1434`
under the private evidence root.

## Staging coverage at 03:24:54 UTC

For the fixed `1a47f8f7a7..fd63d53f3b` range, 750 leading IDs
appeared in ordinary commits on all merged sides. Of those, 734
had the current fleet staging hold. The 865 matching commits
include 71 tasks with multiple commits. Of those commits, 124
mention other task IDs and are excluded from the leads.
One task can have both mixed and single-ID commits.

| Held briefs | Named test leads | No lead found | Total |
|---|---:|---:|---:|
| Acceptance criteria present | 150 | 94 | 244 |
| Acceptance criteria absent | 336 | 154 | 490 |
| Total | 486 | 248 | 734 |

The report located 970 candidate methods in 527 classes and
279 modules. Two of 1,585 historical versions could not be
parsed, so the entire affected module was left out. The initial
attempt stopped when the queue moved. Parsing Git history first
shortens the time between the two checks of the queue. The second
attempt reused method names by Git object ID in an isolated reader.

To refresh this view with the read-only Sampo tool, give
`python3 -BI scripts/sampo_reconcile.py --staged-recovery`
two full commit IDs, base then staging. The report pins the tree.
For each task, confirm the original request, split shared changes
by ownership and establish missing acceptance criteria before
assigning a verifier. Run shared checks together on the candidate
tree and preserve the per-task result. A method name alone cannot
verify any criterion. The review index in the private receipt
`offline-128/inventory-1012-results/held.json` contains no
requests or commands.

At the earlier 03:19 UTC collection the open index recorded 3,093
tasks. Of these, 1,084 were captured, 835 planned, 140 active,
54 verifying, 949 blocked and 31 deferred. The 424 visible inbox
entries overlap this queue. The merge cache at `1312dfac1654`
listed 138 ahead and 77 clean. Of the clean lanes, 56 lacked a
return, 12 had a stale return, eight had a current return and one
was reviewed. None had a current clean acceptance. A fresh
comparison at the actual integration tip is required.

## Staging holds at 02:35:21 UTC

At the December 22 reading, trunk `e318040c57` had **3,129 open**
records. The 474 inbox IDs were all captured. The open index had
1,136 captured, 965 planned, 144 active, 57 verifying, 796 blocked
and 31 deferred. Open and closed IDs were disjoint.

Of the 796 blocked, 551 matched a staging hold and 245 had other
reasons. Four of 555 IDs on the attempt list did not match. Preserve
T-3358's separate hold. T-6440 and T-6925 were already done on
December 7, and T-9378 was dropped on December 14. Do not reopen
or close any of those tasks from this list.

Compared with 02:01:07, the inbox shrank by 106, staging holds
increased by 217 and open records increased by three. The closed
index showed no updated records in this interval. Count the
movement separately from completed deliveries. The read-only check
in `offline-128/inventory-996-results` reread the two indexes,
inbox and trunk ref around the brief scan.

## Staging holds at 02:01:07 UTC

December 22 on trunk `e318040c57`. The open index contained **3,126**
unique tasks. There were 1,243 captured, 1,064 planned, 149 active,
57 verifying, 582 blocked and 31 deferred. All 580 rendered inbox
IDs already occurred in the captured set. The closed and open indexes
were disjoint. Since 00:46:41, the closed index had 480 updated records
marked dropped and five marked done. These are record updates. Neither
an update nor a smaller open queue proves a completed delivery.

Of 582 blocked briefs, 334 carried the staging hold text and 248
did not. Among blocked briefs updated since 01:29:36, 266 of 268
carried that text. The hold prevents building a second copy while
staging moves. A batch can contain unfinished work.

The lead's attempt list had 335 IDs. T-3358 was already blocked
without this reason. Preserve its original hold. The script appends
after invoking the block command, so read back the brief before
counting an applied hold or deciding which one to lift. Reconcile
the task's acceptance criteria, remaining batch notes, merged changes
and destination checks before any close.

The read-only census in `offline-128/inventory-983-results` pinned
the build and reread both indexes and the inbox around the scan.
The attempted-ID snapshot was separate. The earlier cross-check
in `inventory-982-results` also saw one unmatched attempted ID.

## Queue snapshot at 01:29:36 UTC

On December 22, trunk e318040c57 had 3,157 open tasks. The index
contained 1,371 captured, 1,218 planned, 159 active, 57 verifying,
321 blocked and 31 deferred. Of 709 visible inbox IDs, 708 overlapped
captured tasks. T-14257 was already dropped in both its brief and the
closed index. Do not dispatch from the rendered inbox alone. No task
appeared in both indexes.

Since 00:46:41 the open count fell by 376 while the blocked count rose
by 69. The closed index contained 449 dropped and five done records
with updates in that interval. These are modification times on current
records. Changes of status, new arrivals and older edits prevent attribution
of the net change to closures. No delivery credit follows from this count.
Both inputs were read twice with a matching trunk commit. The later pass
also checked the closed index. See `inventory-926-results/summary.json`
and `inventory-958-results/summary.json` in the private evidence directory.

## December 22 · Recheck accepted work against the current brief

At 00:46:41 UTC the open index on e318040c57 had 3,533 distinct
briefs. The split was 1,644 captured, 1,318 planned, 221 active,
67 verifying, 252 blocked and 31 deferred. All 945 visible inbox
IDs were captured. The stable index, inbox and trunk checks are in
`inventory-926-results/summary.json`. The longer branch census changed
mid-scan and was excluded. Keep the 23:45 inventory for historical links.

At 00:45 the separate merge cache reported 141 ahead. Among 80 clean
cases, 56 lacked a return, 14 had a stale return, nine had a current
return and one was reviewed. Zero were marked accepted and clean.
See `metrics-925/counts.json` for the cache only. Its open index changed.

At 00:12, 174 of 230 recorded accepted tips were reachable. The
read-only classifier recommended owner checks on 161 and rechecks on
13. The 13 had 52 criteria. By 00:43, 11 of those briefs had moved
to dropped. Those exits earn zero deliveries. Of 192 remaining accepted
records, 141 were reachable, 139 needed owner checks and two still
needed rechecks. The 63 holds and 61 changes overlap the owner checks.
Repeat `scripts/sampo_reconcile.py --accepted-recovery` on a new tip.
The private evidence is in `metrics-920/accepted.json` under the
offline directory in [BASELINE.md](BASELINE.md).

| Batch | Historical evidence | Remaining action |
|---|---|---|
| T-13517 | All nine required names absent. Eight second parents and the initial T-13509 pair 4fa02a04ca and 4b67751cd0 reach ac6a1052cf. | Independently confirm member identity and rerun the current criteria against reviewed objects. |
| T-13562 | Captured. Its one criterion references the fence suite. | Check current scope and ownership before scheduling. |
| T-13667 | Fifteen named second parents reach 1bf08d14ad. T-10520 and T-5809 still match. Thirteen refs are missing. | Preserve evidence with the drop review. |
| T-13245 | Both requested review subjects occur before aef9084aa1. There are also later reverts of several UI changes on that branch. | Check what survived before reusing any evidence. |

`history-914/members.tsv` records each merge or initial pair and the
exact historical SHA. Git ancestry reached both accepted objects and
e318040c57 for all 24. The check pinned live refs and source digests
at both ends. A missing ref has no provable last tip from its merge
subject alone. None were recreated. Recheck changed briefs separately.

## December 21 at 23:32 UTC · Lane and inbox reconciliation

The open brief cache has 3,658 records. It reports 1,598 captured,
1,489 planned, 222 active, 67 verifying, 251 blocked and 31 deferred.
There were 862 visible inbox items. The inbox overlaps the captured
briefs. A separate triage pass can use different visibility criteria.
Do not add its count to the open total.

The a315b0e11a merge cache shows 144 ahead. Of 83 clean branches, 56
lack returns, 13 have old returns, 12 have current returns and two carry
reviews. No clean entry has current acceptance in this cache. One task
is unknown. Recheck live ownership and the exact tip before each action.

| Return | Test or review to require |
|---|---|
| T-10333 at b775712ea8 | Run test_callcards and test_smith_cards on the combined card registry. Confirm examples, grouping, cut warnings and source counts. |
| T-10339 at f80bf66355 | Run test_task_verbs_in_lane, test_cli.NextAction and test_lanes.UnmergedReport. Require one verified land. The built phase leaves status verifying. The archive lookup relies on a retained conventional task ref. |
| T-10341 at 0c713eee1e | Run test_lanepilot.CacheKeepsOpenTasks, VerdictCache and CacheHitReport. Require the original cache key and no verdict text in miss logs. |

The three workers returned after the one-hour stops at 23:20:26,
23:22:00 and 23:29:24 UTC. Their original commits plus uncommitted
edits were copied independently only after each worker exited. Receipt
directories under offline-128 are symbols-871-results, built-872-results
and lens-873-results. Check source/SHA256SUMS before recovery. Review
the changes that diverge from the brief before considering task closure.
No original task was accepted or marked done by this recovery.

## December 21 at 23:17 UTC · Prior acceptances after branch removal

Run `python3 -BI scripts/sampo_reconcile.py --accepted-recovery` from
the Sampo checkout. This read-only view walks the build ancestry once.
It includes open briefs after their original lane has gone. It changes
no claims or task status and runs no code from task returns. Recheck
the exact build and brief versions after any concurrent change.

The a315b0e11a scan found 230 open briefs with a recorded acceptance.
Of those, 56 accepted commits were outside the build history and 174
were reachable. All object names were well formed. The 174 break down
as follows, in priority order.

| Action | Count | Next check |
|---|---:|---|
| check_owner | 138 | Verify the recorded lane, worker or pilot with its current owner. Historical markers can survive an exit. |
| held | 7 | Resolve the recorded change request, escalation or proof gap. |
| shared | 0 | Separate obligations covered by the same accepted commit. |
| changed | 1 | Compare the review and return tips again. |
| recheck | 28 | Review the current requirements and run independent checks before any new builder. |

The 28 included 17 planned, nine active, one blocked and one captured.
A reachable acceptance can have been reverted or superseded. Verify the
present behavior and honor any hold outside these fields. The report does
not indicate readiness for automatic closure.

T-10276 shows why. Accepted commit 3c3a29154a is reachable from trunk.
Merge 9af5d57458 included the work and 68ad243633 corrected a test helper.
The isolated a315b0e11a checkout passed all 48 tests across
`test_builder.Contract`, `test_ptier_audits.LinkedTestsMustHaveRun` and
`test_task_verbs_in_lane.BuilderTaskInLane`. The recorded worker PID
was absent in the matching host namespace at 23:17:55. A review request
remains. Inspect the previous return and its outstanding changes before
releasing any claim. Keep it open until the normal gate confirms it.

## December 21 at 23:00 UTC · Distinguish clean application from readiness

The a315b0e11a merge cache listed 142 ahead and 83 clean. The clean
entries comprised 56 missing returns, 13 stale returns, 12 returned
and two reviewed. No clean entry carried a current acceptance in that
cache. Query the current refs and briefs together before consuming a
return. The earlier live branch scan used different selection rules.

| Task | Retained evidence | Next decision |
|---|---|---|
| T-10163 | First-review advisory and exact-tree tests in a private port | Observe new outcomes with the relay disabled |
| T-10276 | Contract 17/17 and BuilderTaskInLane 12/12 on unchanged a315b0e11a | Reconcile the missing returned branch and original criteria |
| T-10324 | Markdown section reader and independent checker | Review current port, reproduce original refusal separately |
| T-10325 | c01832d477, timeout at 22:19:33 | Require the missing 800-match proof and verify corrected tally |
| T-10328 | 5ec5a2f904, timeout at 22:21:41 | Retest actual tip for manifest compatibility and checker accuracy |
| T-10331 | 86c63105ca, timeout at 22:28:56 | Retest range, fence and output bounds on destination |

T-10333, T-10339 and T-10341 still had live workers at 23:00:02.
Leave their worktrees with those owners. Private ports do not close or
supersede the original branches. See the [baseline](BASELINE.md) for
the scope of the command sample and its limitations.

## December 21 · Ported behavior awaiting the next release

* T-6309 at 194af261434c supplied the intent for two independent
  ports. The hook and cost fixtures both pass. Leave the old divergent
  return intact. Review the combined source and retest at the new tip.
* T-10739 at 2c84b698b54f supplied the earlier scanner design. The new
  standalone checker passes on combined source. Default sweep admission,
  registry migration and the remainder of the criteria remain open.

See the [report](../REPORT.md) for measurements and limitations. No
queue or review state is inferred from these ports.

## December 21 at 21:45 UTC · Current returned work on a315b0e11a

The read-only trial used 457 local branches outside the build, of which
171 had conventional foreman task names. Of 193 branches claimed by open
briefs, 72 had no return, 77 awaited changes, 14 had stale returns, 11
were ambiguous, seven had mismatched owners, one carried an acceptance
record and 11 had current returns. These populations overlap. This live
Git query includes generated names. The earlier merge cache is a separate
observation. Neither is authority to close tasks.

The owner check removed T-8591 from the return list because it pointed at
foreman/T-8274. Verify the recorded owner before reassigning or editing it.
The remaining 11 returns were checked against the same build and stable
refs. The snapshot and aggregate counts are in the private returns-825
receipt. Preserve the old branches until implementation and proof agree.

| Task | Tip | Disposition |
|---|---|---|
| T-13995 | 170a30354293 | Clean trial, staged in the native candidate. Await its verdict. |
| T-7473 | a003a5c4eebd | Clean trial, staged in the native candidate. Await its verdict. |
| T-14090 | 8998be00634c | Clean trial, staged. Reconcile the lead's T-14830 correction. |
| T-14555 | 4b9fe1c1de63 | Clean trial affects a sealed fixture. Require independent review. |
| T-6864 | f2dc28e0948f | No recorded checkout. Reconcile the previously ported subset. |
| T-9328 | af8dde98d5b7 | No recorded checkout. Check original acceptance and current tests. |
| T-10739 | 2c84b698b54f | Conflict, six commits ahead. Recover static checks against current source. |
| T-10737 | de3612e75c6b | Conflict, six commits ahead. Reconcile the existing partial speed improvements. |
| T-6309 | 194af261434c | Conflict, 45 commits ahead. Port lead cost and read-streak behavior separately. |
| T-6159 | 7e48eb0bed68 | Conflict, 28 commits ahead. Retain previous ports and measure remaining context goals. |
| T-7678 | dd98f5f01732 | Conflict, 16 commits ahead. Reconcile its base marker and earlier ports. |

## December 21 at 14:00 UTC · T-6815 acceptance replay

On `8ab2f5885695`, the twelve named runner queries and the night-plan test returned success for 225 test executions in 103.3 runner seconds. Selections overlap. A separate private home dry run listed the card check at $0.00. No model requests were sent. The original lane remains divergent. Preserve its extra changes, review the source ports individually and require the real model exam under the approved settings before making any model-quality claim. See the [source replay](BASELINE.md) for the named-definition failure outside the small fixture.

T-14736 still requires five full checks under comparable load. The first four completed private runs on the 91, 97 and 101 commit candidates reported no failure in the three named methods. All four suites had other failures and the worker loads differed. Keep the task open. See `races-626-results/initial.tsv`.

## December 21 at 13:23 UTC · Release attribution and missing acceptance criteria

The local inventory in `join-616-results` matched 230 of 306 candidate subjects to 92 distinct primary Sampo IDs. The other 76 subjects lacked a leading ID. The 306 include T-14764 and T-14285 as separate follow-ups and precede the deadline and later review corrections. Hash checks covered the 92 briefs including two archived ones, plus T-14733 and T-14735 for the release owner. Fifteen primary IDs were done and four dropped. Of the 73 open, 32 were planned, 28 captured, seven blocked and six active.

* Twenty-seven open primary IDs had no acceptance boxes. The private `PROPOSALS.md` gives each a proposed criterion, a separate remaining check and a cross-reference to `proof-map.tsv`. All 132 matching methods passed on `c3dc1a523808`. No task was started or closed.
* Thirty-nine had unchecked criteria only. Six tasks had a recorded planning refusal. Review the original scope and any merged work before attempting new plans.
* Seven had every criterion and step ticked. T-10830 and T-12707 still need their actual release proofs. Check T-12429 for the originally required remote-worker evidence. Reconstruct T-10095, T-6815 and T-7678 against their unmerged work, and check T-3589's previously dirty lane before any disposal.

Reconcile again when the heads, briefs or checks change. A matching subject alone cannot establish authorship, acceptance or delivery.

## December 21 at 11:23 UTC · Earlier branch work hidden by later checkpoints

At 11:15:49 and 11:17:52 UTC, the same 451 names with 442 tips were unreachable from `e90dd8eafe`. The comparison included all 1,868 local and locally recorded remote refs. No fetch ran. The isolated 170-commit rehearsal ended at `5f5a203b334f`. Against it, independent trial merges for all 168 canonical pending task tips found 167 conflicts. The sole clean candidate T-14555 still needs protected fixture review. Of 74 branches with changelog conflicts, only four conflicted there alone. A total of 139 touched conflicting test paths. The leading code conflicts were cli.py (58), lanes.py (47) and hooks.py (44). Counts overlap. See `tipdelta-580-results/{merge.tsv,paths.tsv,origins.tsv}`.

A task base equaled the branch tip in 21 cases and fell inside the branch history in another 21. The review tool now reports `earlier_work` for these cases. The first-parent base is the nearest first-parent ancestor reachable from the build. The commit count runs from there to the tip. The count through the checkpoint is the portion omitted from a base-to-tip comparison. A branch created elsewhere or subsequently reset may have a different starting point. Across all 168 branches the oldest retained creation record agreed with this comparison on 147. Thirteen disagreed and eight lacked a creation entry.

| Returned work | Recorded base | Earlier comparison base | Earlier commits / total |
|---|---|---|---:|
| T-6630 | 778e6d486a70 | 6f55c5dc8d03 | 1 / 6 |
| T-6864 | 73fa8b6a9a01 | 086b531b3cf2 | 3 / 6 |
| T-7678 | dd98f5f01732 | 9a17b4a3f2bb | 16 / 16 |

All three comparison bases match the branch creation records. Review the earlier changes separately against current behavior. Do not infer authorship, readiness or completion from this signal. A private replay of the new helper on all 168 inputs walked 47 histories and returned all 42 expected hints. See `originrange-581-results/compare.log`. The two original T-7678 controls failed before the new field was added. All 48 lane tests passed after the change.

## December 21 at 07:13 UTC · Return matching and dependency checks

At 07:08:57–07:09:16 UTC on `e90dd8eafe`, the Sampo snapshot covered 11,142 brief IDs. It found 3,702 open items including 897 visible inbox records and 842 main queue records. The 225 hosts and 1,065 hidden members are overlapping views of the work. Of 168 unmerged canonical refs four matched returns and zero met every integration condition. T-14555 still needs protected fixture review. T-6630, T-6864 and T-7678 diverged on 13, 9 and 4 paths respectively. Recheck current heads before acting.

Of 115 dependencies absent from the main queue, 107 point to open excluded tasks and eight to done labels. All exist. T-5278 and T-5279 have reciprocal raw edges under T-14671. This affects 42 planned tasks in the expanded graph. Preserve the host until split order is reconciled. T-14235 has 60 direct waiters and still depends on T-13451 and T-13454. Reachable commits alone cannot settle those checks. Use the private inventory-461 snapshot for this count. A later fingerprint changed with the same ID set.

## December 21 at 06:40 UTC · Queue and merge eligibility

The Sampo-only index on `e90dd8eafe` had 3,700 open records. The 896 visible inbox rows were already captured. Count them once. There were 1,643 captured, 1,590 planned, 233 active, 138 blocked, 70 verifying and 26 deferred. The 140 ahead entries included 84 clean applications. Of those, 61 lacked a return, 13 had stale returns, nine had a current return and one had a review. Zero were clean with a current acceptance. Source `metrics-454/flow-21.json`.

Six private ports for T-6815 on `159c35e212` cover seven of thirteen acceptance lines. Their 74 checks passed in separate selections. The candidate ends at `efed0e9df1`. Keep the original divergent tips and the remaining requirements for split authoring, model retries, card exams and fuzzing. The ports still need review and combined checks. The separate T-5960, T-13521 and T-14359 review found no complete original contract. Keep their holds. No task status changes follow from these results.

## December 21 at 03:17 UTC · Inventory after the corrected release check

`metrics-340/flow-21.json` sampled Sampo at `e90dd8eafe`. There were 3,694 open records including 1,634 captured, 1,593 planned, 233 active, 138 blocked, 70 verifying and 26 deferred. All 884 inbox rows were captured. The tracked workflow categories are not a count of agents. The merge cache still had 140 ahead entries and 84 clean. Of these, 61 had no submission, 13 had a stale one, nine had returned and one had review feedback. Zero were both currently accepted and clean. The five other acceptances were outside this eligible group. A later intake or a narrower ready-queue report requires a new join.

* T-12609 had a retained draft. Preserve that checkout. Review the two ported commits from series 335 independently of the draft. Do not count the original lane as merged by this port.
* T-14678 attributed 12 of 72 wiring pieces before and 10 afterward, with both sibling selections still at 6 and 11. The cleaned-up private proof over the unchanged release and real recorded start selected seven executable obligations. All 87 control checks passed and each reversal hit a failing assertion. This used minimal metadata and a scratch ledger. Require the actual audit and close separately.
* T-12183 covers a subset of T-13519. Two overlapping samples of 200 historical merges produced six and one would-be holds after bounding ambiguous anchors, down from eleven and three. Some historical reconciliations were intentional. Review each candidate. Do not turn historical holds into automatic reversions.
* T-14730 was superseded by T-14737 after an acceptance command searched only the latest 60 subjects for superseded wording. Verify exact ancestry, the intended tests and the actual release. The new task still required an audit and scope reconciliation at its first attempt.

## December 21 at 02:18 UTC · Review before landing

The read-only Sampo snapshot at `01f0924449` found 3,693 open records. It counted 1,633 captured, 1,593 planned, 233 active, 138 blocked, 70 verifying and 26 deferred. All 883 visible inbox rows already appear as captured work. Nine inbox rows had criteria and 20 had steps. Never add inbox volume to the open total. These counts precede T-14735.

Of 140 ahead entries in the merge cache, 84 applied cleanly. The following groups are mutually exclusive stages of those 84. The cache can age and does not cover every Git ref.

| Stage | Count | Next action |
|---|---:|---|
| No submission | 61 | Inspect retained edits and the owning task. Recover the original evidence before seeking a return. |
| Stale submission | 13 | Compare the exact old and new tips. Recheck changed behavior. |
| Returned | 9 | Check each against the current task, review history and scope. |
| Reviewed | 1 | T-13825 names the T-5593 branch. Resolve the change request before integration. |
| Current accepted and clean | 0 | No automatic merge here. |

The five accepted entries outside the clean group are T-14359, T-14367, T-6815, T-6936 and T-7466. The accepted field alone omits other blockers. Preserve interrupted work and independent change requests. The private records are `series-321/flow-21.json` and `return-status.json`. Earlier Git-wide trials below used a different population.

## December 21 · Dependencies inferred from other work

The private snapshot at `66a11714ee` in `records/holds282/holds.json` has 1,149 dependency links. Of these, 337 are inferred, including 263 naming active tasks and 59 naming unmerged lanes. Of the 528 waiting units, 259 have only inferred holds. Those 259 include 129 captured, 111 planned, 14 active, three blocked and two verifying units. They are a review list. Releasing them all would create competing assignments.

| Waiting unit | Only inferred predecessor | Observed condition | Disposition |
|---|---|---|---|
| T-12790 | T-12696 | Clean, reachable tip `e97697e78f`, missing approval | Obtain fresh review before release |
| T-7204 | T-3516 | Reachable `b3b86f411f`, 437 changes, unresolved merge | Preserve the checkout and isolate the conflict |
| T-8256 | T-7909 | Reachable `2e0603ff38` equals the base | Locate actual work and check the task criteria |
| T-8689 | T-8669 | Old builder record, no current branch | Check the landed cost attribution and confirm ownership |

T-8669 already has implementation work in `c99730c70b`. The isolated `test_cost test_targets test_live` run passed 491 tests in 74.1 seconds at `3398b5de80`, including lead reply attribution. That covers that candidate only. Leave all four live assignments intact while the integration owner checks eligibility.

## December 21 at 00:10 UTC · Verify the trains already on trunk first

The private snapshot at `66a11714ee` read 11,122 Sampo briefs. See [the baseline](BASELINE.md) for counts and `records/gates270/{rank,graph,routes}.json` for the dependency edges. The first two tasks below have no open prerequisites in the projected graph. Their downstream counts overlap. Only four work units depend on just one of them.

| Task | Reachable downstream records / units | Units waiting solely on this one | Next check |
|---|---:|---|---|
| T-5007 | 277 / 126 | T-5430, T-6613 | Compare sibling train behavior at `ab3f247ecd` with the brief. Verify parent-only landing, red attribution and ordinary lanes. Keep the divergent original tip `5708857c35` separate. |
| T-5083 | 271 / 126 | T-5086, T-5087 | Check the rest of the suite runs exactly once after a staged pass, including a resumed close. Then check failure attribution and ship receipt completeness before T-5090. |

The December 13 conflict line on T-5083 is historical. The registered checkout was clean with no merge in progress, and returned tip `4ecaa46703` is reachable through `66d16d19a2`. Review the ten-file landing including four paths beyond the literal scope before seeking current acceptance. Historical reachability does not authorize a close. There is still work in T-5098's checkout and a merge in progress for T-6738 at `f3383ed8cf`. Preserve both.

On the private `f70ed381e0` candidate, 144 checks passed in the train, behind-check, trace, ship and live-train suites. Another 87 passed for related waves. The records are `trains270` and `waves271`. They support a fresh review of current behavior. Neither old lane was merged or credited here.

## December 20 at 23:45 UTC · Where consolidated work lost its checks

At `1874eab2ef` the index and task files agreed on 3,693 open Sampo records. The original contract scan counted 3,667 in 0.63 s. Including deferred work and checking consolidated requirements raised coverage to 3,693 in 1.02 s. The expanded scan found 6,629 criteria, 1,223 extra copies across 49 tasks and zero unreadable files. Do not collapse similar criteria across different tasks.

* Of 330 open consolidated parents, 325 were planned, four active and one verifying. None bound a check to any of its original requests. There were 1,769 distinct originals. Of the parents, 304 lacked even one verification command. Of the originals, 1,642 lacked checks. These are nested requirements, so adding 1,769 to the live queue would double count the work.
* We found literal test references pointing at existing files for 74 original IDs and Git subject matches for 164. The union was 190 IDs. Nine parents had at least one such lead for every member. Reading those 32 originals surfaced evidence gaps even in this favorable sample. There is no basis for treating the other 321 parents as a uniform group. Reproduce from `folds-260-results/{fold,orig,hist}.py` and `records/{before260,after260,fold260,orig260,hist260}` in the private handoff.
* Separately, `series-260/member-checks.tsv` proposes two bindings for T-14197 and seven for T-14009. The in-memory parser and proof checks in `records/draft260` found all nine bindings and gave zero credit. Keep the interruption check for T-12570 distinct from a cross-process crash trial. Run T-12831 against the corrected handoff parser. No task was edited.

| Reviewed group | Evidence on acb6daf799 and remaining work |
|---|---|
| T-13901, T-14012, T-14058 | 19 originals, 103 fixture passes. Check grade coverage, actual rounds, intake isolation and host interrupt delivery. Paths, original IDs and dispositions are in `groups-261/NOTES.md`. |
| T-14167, T-14172, T-14196 | Check the combined CLI map, per-task cost attribution, moved session transcripts and the saved planning result. |
| T-14205 | The Python scene probe lost the same title suffix in three layouts. Patch 132 preserves both sample titles at four sizes. The docked surface and current visual review remain open. |
| T-14225, T-14235 | Measure false warnings on successful plans and hazard coverage on populated files. Both old T-12700 tips are reachable and 36 tests passed. T-8289 remains planned. T-12980, T-12261, T-12311 and T-12137 still require independent evidence. |

The last six parents account for 13 originals. See `groups-262/NOTES.md` and the two selector lists. The runs had 90 and 91 passes, with nine in common, giving 172 distinct checks. The existing review and scope rules still apply.

The merge cache on this tip showed 140 ahead, 84 clean and zero accepted clean tips. The 84 split into 61 missing returns, nine returns, 13 stale returns and one reviewed. Review T-5960 separately. Its accepted `7aee6b9127` and later `541503d589` differ. The latter still had requested changes. The more recent T-13772 merge omits the old builder path. Preserve all eight unchecked criteria and use `queue-257-results/NOTES.md` for the source comparison before selecting a port.

## December 20 at 23:30 UTC · T-13538 sweep on 1874eab2ef

The open index had 232 active tasks. All 72 without a lane field had direct merges. Eighteen had prior refusals. Inspect the refusal or verify the merge before allocating any new builder. Among 347 open tasks without a lane field and with landing history, 194 lacked branch confirmation, 36 had a recorded refusal and one was waiting on review. Of the other 116, only 93 had runnable status. This selection precedes verification.

Three read-only calls to `train._merged_lanes` on the same index and trunk tested the 40-slot limit. The original selected 22 planned, ten active, six captured and two blocked tasks. The candidate selected 24 planned and 16 active. The new slots went to T-10453, T-10454, T-10465, T-10495, T-10496, T-10499, T-10504 and T-10506. A first implementation listed 202 exclusions. Keeping the existing marked-merge rule cut that to 76, compared with 80 originally. The latter two implementations selected identical IDs. Review the preserved check and audit requirements on each selected task. No new close is implied.

Reproduce with the private handoff `batch-255-results/{facts,stage,exec255}.py` in isolated state. Compare `records/actual255{pre,post,final}/actual.json` by trunk, index hash, ordered IDs and status. Only the no-lane subset was replayed. Separate fixture tests cover tasks with lane folders, holds arriving after selection, empty-lane removal and the final pending commit.

## December 20 at 23:04 UTC · Reconciliation against 1874eab2ef

The 168 named task tips in the frozen branch audit include 1,306 distinct commits outside trunk. There are 239 merges, two empty commits, 30 exact change matches, six more with identical edit text at shifted positions, and 1,029 linear commits requiring inspection. `series-243/ports.py` preserved paths, modes, whitespace, hunk lengths and context. `present.py` compared the resulting files to trunk again.

* Only the three mirror restorations T-10732, T-12266 and T-13148 matched prior changes for every commit at their tip. Each touches 245 mirror files. Just 12 of 245 still match. Replaying them would replace newer records.
* One of 36 historical matches retained the full resulting files. T-14456 commit `5d1cb50916` already has the port `db40451aa2`. Its incident exam passes. Two earlier deletions of ANDON.md on T-6626 and T-6237 also match the current absence of the file, with no evidence of substantive completion from that fact.
* T-13521 remains open. Its two committed changes concern T-12354 and T-13150 and have equivalents. The four requested checks concern T-11354, T-12305, T-11404 and dropped T-6355. Review the remaining working edits separately, retire the stale check through contract review and resolve the T-5960 dependency. See `queue-244/MATRIX.md`.
* T-13825 is the lone reviewed entry among the 84 clean ahead lanes in the snapshot. Its tip `ddc0682bc523` is on the dropped T-5593 branch. A pilot requested changes and its logged conflict repair exhausted two attempts. The partial port `efc715dfad` implements manual waits. The two contract checks for automatic rewrites have no matching method in test_wait on this trunk. Keep the review hold. The available wait, friction and incident checks passed 15 tests in `records/wait247`.

Of 140 cached ahead lanes, the 84 clean ones comprise 61 without a return, 13 stale returns, nine returned and one reviewed. No accepted tip was clean and ahead. The release owner still needs to verify every actual destination. See `records/ports243` and `records/present246` for the full commit-indexed comparison.

## December 20 at 22:39 UTC · Unmerged tips and six captured requests

On `1874eab2ef`, `python3 -Bs scripts/sampo_reconcile.py --branch-order` found 451 unmerged local or locally available tracking refs and 442 unique tips. The walk covered 9,889 commits and 305 outer tips. Of the 168 tips with task IDs, 119 were outer tips. The 49 others share unfinished history with another tip. Each still needs its own review. Historical reachability cannot establish readiness to merge.

The same script with `--inbox-recovery` examined 20 matching commits for 13 eligible user captures and found runnable tests for six. All six lacked written acceptance checks. The recovery reviewer ran all 28 discovered selectors in an isolated copy of that commit and eight additional checks with one overlap. All 35 distinct tests passed. No closure, live grant, changed scope, or scheduler start followed from the result. See `series-236/{inbox-recovery,branch-order}.json` and `records/{inbox242,inbox242extra}/log` under the private handoff root.

| Task | Verified behavior | Next check before acceptance |
|---|---|---|
| T-12810 | Five commitment tests cover truncation and binding. Real Stop fixtures bind an unambiguous open task and reject an ambiguous one. | Hook reviewer should exercise a reply containing a check, confirm exactly one appropriate criterion, and confirm that replay cannot inject or duplicate a command. |
| T-12825 | The brief carries its evidence and ownership rules once. Related checks cover when repository rules belong in the brief. | Context reviewer should inventory remaining prose across rules, templates and skills. Require an equivalent executable check before removing a rule. Measure prompt size on matching tasks. |
| T-13182 | Three overload cases preserve spikes across a failed write and wait for recovery before reporting the next one. | Operations owner should verify a real spike and evaluate seven days of reports before considering automatic shedding. Keep active control off. |
| T-13538 | Thirteen tests cover planning, ownership, timed sweep, retry stops and disk admission. | Scheduler reviewer should run the actual end-to-end batch, blocked review and cleanup cases on disposable fixtures. Require independent evidence for each automatic repair before enabling it. |
| T-14233 | Four budget tests report refused or busy changes and preserve an already applied result. | Hook reviewer should verify lead-pane exclusion and the genuine input path using a simulated terminal. Preserve the real budget. |
| T-14729 | Both existing tests passed for missing names and unrelated errors. | Review the corrected six on the integration tree. The chained setup error test also passed on the private correction. A genuine assertion must still count. |

## December 20 · Existing checks missed by edited-test selection

T-14678 stopped at the second of nine changes. The real `_close_rows` detector lives in `test_wired_gate.Wiring`, outside the selected `test_wired`. A different method in that class calls the function directly. This is why 102 can add the whole class, provided the actual linked set contains it. Across 1,360 possible modules on `221cf36a6f`, the search proposed two. In an isolated replay six selected tests passed before and after, and all nine individual reversals failed by assertion. The second failed in `test_a_qualified_opt_in_cannot_clear_either_gate_without_a_candidate_verdict`.

T-10830 stopped at the dark SVG. Direct Python caller discovery cannot find a generated image check. The task's criterion and the test map both named `test_readme_figures`. With 107 a literal final check of `test_readme_figures.Check` adds that class to the five edited modules. In the controlled selection the three checks passed, detected each stale SVG separately, then passed on restored files. The first harness incorrectly expected two tests in the passing class. Preserve the full three-test result.

Evidence is under `records/{wired231,fig232full,add232verified}`. The two original stops are in `close/out/T-{14678,10830}.finish`. Each live task still needs a fresh finish on the reviewed candidate. Keep these partial replays out of completion counts.

## December 20 · T-12707 close refused

`close/out/T-12707.finish` reported two of three hunks proven. The missed replacement at `plugin/lib/sampo/core.py` in `conflict_guest_range` spans old lines 2089–2094 and current lines 2921–2924 on 221cf36a6f. T-12707 changed a driver comment. T-9589 commit 504bc5c76c changed the surrounding code. The new replacement retains the T-12707 tag. The edited driver tests missed the change in multi-merge review. The larger linked set was 1,343 of 1,360 files with 26,825 recorded seconds. The cost ceiling prevented it running.

On 221cf36a6f, three existing methods of `test_audit_prep.ConflictGuest` passed. Reversing only that replacement twice produced three failures both times. All included an unwanted host.py in the review of f.py. Restoring the exact bytes restored three passes. See `series-226/one.diff` and sibling records `{baseguest,reverseguest,confirmguest,restoredguest}226`.

The proposed selection took 60–76 ms on three passes over all 1,360 Sampo test module names. It added just `test_audit_prep.ConflictGuest`. The historical list of 1,343 modules was not available in the close summary. Verify membership on the next full integration attempt. Keep the refusal if the class is missing or the reversal survives.

## December 20 at 21:32 UTC · T-14533 review queue

The original batch tip 5f79515ddb is reachable from 221cf36a6f. History includes a revert and reapplication at ed7df53362. Inspect the present behavior for each member before reusing evidence. The nine obligations remain separate.

| Task | Evidence and next step |
|---|---|
| T-14508 and T-14509 | Status and reason exist on new rows. The retained logs include 21 MCP calls. Run the named tests and record current proof against each brief. |
| T-14510 and T-14511 | Five distinct cards among 91 offered names were also called, a 5.49% overlap. Of the offered cards 84 have at least 20 retained offers and no calls. They might already be held. Test current exposure separately. |
| T-14512 through T-14515 | The four blocked children have synthetic replay evidence and private changes in series-221 and series-225. Review the card paths outside the original scope. Use [baseline](BASELINE.md) for case counts and limits. |
| T-14516 | Original paired result is one fewer pass with cards on. Three additional passes are required. Keep open pending a comparable independent run. |

The latest replay of the ten additional patches used isolated indexes on five bases. The thirteen including the conflict series applied and reversed on four bases. The earlier 22 changes plus these thirteen form a single private candidate. Apply one representation only.

## December 20 · T-14514 in T-14533

Review the protected CLI path, per-file numbering and version comparison as three separate changes. The private series applies and reverses on 221cf36a6f, 7daf887628, f0dad4511d and 0edf09000a. The last base plus all three changes is the tested tree ee5764e9f4a858e4f068cb3b58cd4555f6fcd067. Keep the original batch open for its other criteria. A protected output stops the attempt. A stale output requires a fresh single-file scan, review and a new decision inside the assigned lane. The [replay](BASELINE.md) uses synthetic fixtures only.

## December 20 · T-14431 review

At `0164509b2f`, the lane filters a standing test rule using names and at most 200,000 characters of the test file. The same filter could affect a held acceptance run. The three isolated replays in `series-217/report.md` each found 299 standing rules. The proposed filter would drop 244 of 340 selected paths on a lanes.py change, 223 of 339 on cli.py and 129 of 340 on core.py. These are selection counts. Runtime and false-negative rates remain unknown.

Take only the reporting change after review. The current selection caps each hub at 40 candidates, then adds independent sources. A file still selected elsewhere must stay out of the deferral count. The text limit prevents a large change from filling the builder's context. T-3939 still needs timing and coverage evidence. T-4259 needs its own evidence-run measurement because the affected path returns before the full-gate marker. T-6398 needs a measured replay of dependent selection and its periodic sweep. These three tasks and the historical branch remain open.

## December 20 at 21:08 UTC · Current returns and inbox

`python3 -B scripts/sampo_lanes.py --returned` on `221cf36a6f` scanned 168 local task tips outside the build. The index and tips remained unchanged across the trial. It found 66 missing returns, 44 requests for changes, 26 outside the open index, 17 unbound, 10 stale, one mismatch with acceptance and four current returns. The source is `series-215/returned.json`. Checkout contents are unknown.

| Current return | Evidence | Disposition |
|---|---|---|
| T-14555 `4b9fe1c1de63` | Clean trial, two changed files, protected fixture | Preserve the hold. Review the protected change against the existing separate repair. |
| T-6630 `ea4ce57b0b3f` | Eleven conflict paths | Rework only missing behavior. Keep independent review. |
| T-7678 `dd98f5f01732` | Three conflict paths, one shared with T-6630, start equals tip | Recover the true start and compare the saved revision before any port. Serialize the shared path. |
| T-6864 `f2dc28e0948f` | Missing checkout record | Recover ownership, return evidence and a review of the actual change. |

At 21:02:31 UTC the index had 3,711 open records, down two from 20:45. Of 1,638 captured records, 881 appeared in the generated inbox. The rest of the index was 1,605 planned, 234 active, 138 blocked, 70 verifying and 26 deferred. Counts overlap the branch list.

Of 1,207 items from user, steer and intake sources more than three days old with no verdict, 856 were assigned or in batches. The 351 independently reviewable items included 67 captures. The planner's stricter direct-request filter admits another 58 captures to consideration beside the existing four urgent items. Count actual launches separately. Of 2,213 past-clock records of all kinds, 855 were independent and 1,358 already assigned. The page and report now distinguish those groups on the private branch.

The T-13175 sample had 40 unique IDs and 40 evidence fields. No pass receipt documents the first open count after the original drain. T-6152 and T-5570 remain with hosts T-6721 and T-6739. Their requested individual verdicts lack receipts. Keep those obligations open. Full details, fingerprints and separate reversals are in `series-216/INBOX.md`.

## December 20 · T-14366 and its eleven members

The active parent names nine dropped records and two planned records. Some requests have new owners after consolidation. Preserve the history at `22292fb071` and its review. Its stale return does not approve a newer tip. This is a comparison with `221cf36a6f`, with separate tests of the private changes. No record was closed here.

| Member | Evidence and disposition |
|---|---|
| T-10482 | The incident was pruned. `train._hand_close_lines` and `_settle_mechanical` group hand closes and resolve supported gaps. HandCloseGroups and LeftoverBackoff passed. The historical parked-frequency ranking remains unmeasured. |
| T-13486 | T-14040 owns the wait report. `train._why` distinguishes wait chatter from the actual refusal. The sweep still needs a real project lock. See the T-14040 review for separate fixes. |
| T-13504 | The record joined T-7232. SingleLand, LandLockProbe and Merged cover competing landers and busy sweeps. A live independent holder is still a valid reason to wait. |
| T-13648 | T-13916 retains the request. `68d066e3c0` identifies the held lock and tells the caller which operation needs the trunk lock. |
| T-5759 | T-14056 retains the request. LandLockProbe covers live, dead and transient holders in `68d066e3c0`. |
| T-12301 | T-14056 retains the request. TrunkTreeWalk checks `4ca1fe7e14` and `031cb4fb01`. Three serial reads use one recursive tree walk, a changed revision adds one, and two simultaneous cold readers share one. Patch 75 separately covers the merge log. |
| T-13533 | Joined T-4303. `293ee695ac`, `8fbd46981e` and `cdbe02a042` restrict scheduling. Patch 71 narrows brief reads. `b4f32d2b19` keeps pending priority requests after a restart. |
| T-13574 | T-13933 retains the request. `4127636dcf` and `fa5cb15c60` cover deadlines and holder IDs. SlotWaitBound and Gate passed in named210wide. |
| T-12460 | T-13916 retains the request. The real short-lived child in LanePilot was reaped in named210wide. See `56319fa906`. |
| T-14297 | Planned. The existing two-lane tests in Merged check both reuse and actual lock availability. Additional named five-lane CLI measurement at `b000b52c7c` below. |
| T-14294 | Planned. Merged and LandCloseParallel cover ownership, edited tasks, changing proof, reverts and reuse. The one-slot timing failure is explained in DECISIONS. Capture native proof on the final selected tree before closure. |

The T-14297 fixture used a train and five tasks with explicit full-check criteria at one resulting tree. The named merged sweep needed 9.826 s on one capped CPU. The gate count stayed at six from the train through all five closes. The fixture gate is small. This does not measure five real backlog closes.

| Task in fixture | Verify s | Record s | Affected s | Commit s | Advice s | Done s | Sentinel s | Landed s | Other s | Total step s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.1 | 0.1 | 0.3 | 0.1 | 0 | 1.1 | 0 | 0 | 1.9 | 3.6 |
| 2 | 0.1 | 0.2 | 0.5 | 0 | 0 | 1.6 | 0 | 0.1 | 1.8 | 4.3 |
| 3 | 0.1 | 0 | 0.4 | 0.1 | 0 | 0.9 | 0 | 0.1 | 1.7 | 3.3 |
| 4 | 0 | 0.1 | 0.4 | 0 | 0 | 1.6 | 0 | 0.1 | 1.7 | 4.0 |
| 5 | 0 | 0 | 0.1 | 0 | 0 | 0.4 | 0 | 0 | 0.5 | 1.1 |

Rows overlap. Values are rounded to 0.1 s by the existing log. Local evidence lives in `records/five210/result.json` and the replay script in `series-208/five.py` under the coordination directory.

## December 20 at 19:47 UTC · All 17 members of T-14720

Read-only snapshot of `state/projects/foreman-4a056f/tasks/T-*.md` for the 17 IDs in the close list. All 17 still needed a recorded outcome. T-10279 was active and the other 16 were planned. The middle column counts checked acceptance boxes. A checked box alone confers no delivery credit. Claude owns native verification and the task logs after T-14719. Keep all original commands. These are the checks to examine first.

| ID | Checked | Review focus |
|---|---:|---|
| T-14679 | 1/1 | Verify nested verb paths with the wired selection and close gate checks. |
| T-14677 | 1/1 | Check feature opt-in in the actual landing path. |
| T-14678 | 1/1 | Check the reported T-12261 case on the real layout. |
| T-14680 | 1/1 | Confirm live page retirement and the renewed Factory source record. |
| T-14681 | 1/1 | Verify both reporting cases through live and Factory agent tests. |
| T-14667 | 2/2 | Require exact capture keys, including archived and partial-key controls. |
| T-10279 | 3/3 | Test repeat detection, ordering and held concerns together. |
| T-14108 | 2/2 | Check duplicate detection outside the lock and revalidation before publishing. |
| T-14668 | 2/2 | Validate the one-day limit and reassignment. Retain joint proof for row 6. |
| T-14296 | 2/2 | Use last outcome in ledger order and count unreadable briefs. |
| T-6673 | 9/9 | Verify each member, including lane train, acceptance, affected rules and fast equivalence. |
| T-6710 | 10/10 | Verify each member, including audit, release, lanes, train and gate cap. |
| T-12707 | 1/1 | Verify lane merge behavior with the lane pilot and cache checks. |
| T-11128 | 2/2 | Check worker ancestry and absence of an operator marker separately. |
| T-10830 | 2/2 | Rerun finish checks with current lane fixtures and repo shape checks. |
| T-12527 | 2/3 | The integration owner added the existing receipt test below to criterion 3 by 20:10 UTC. Verify the complete command. |
| T-5050 | 2/2 | Keep open while 967 disputed changes lack attribution. Retain the driver checks. |

For T-12527, the two named modules ran 108 tests successfully even with only the `hashlib` import removed from `budget.py`. Adding `test_second.Rival.test_paid_rival_receipt_names_the_task_and_role_once` passed 109 tests on `22c6eaa244`. The extra test failed on that same mutation at the call to `hashlib.sha256` inside `session_hash`. Logs and the one-line mutation are in `records/{quotacontrol201,quotaablate201,quotawitness201}`. The test uses a fake CLI.

## December 20 at 19:32 UTC · Disposition of the 23 new Sampo records

I compared the December 19 local inventory with the 19:00 UTC open index and reviewed the added Sampo briefs against `ffa15e90a8`. These are work recommendations. No acceptance, merge, or closure follows from this list. The detailed source comparison is in `window-189/delta.tsv`. Recheck current owner, tip and checks before assigning any item.

| Task | Next owner and check |
|---|---|
| T-14691 | Integration owner checks the three closes against the same release. T-10858, T-11758 and T-9983 were still verifying despite their checked criteria. |
| T-14693 | Verifier compares hook timing on T-7318’s merge `9d41eb6a9a` and its parent. Preserve the conflicted revert evidence and verify the current behavior independently. |
| T-14694 | Release owner maps all eight checks to their exact integration revisions, including UI evidence. A suite pass alone cannot supply them. |
| T-14697 | Verifier reviews the [50-lane timings](BASELINE.md) and three receipts. Carry the fixture limitation into the T-7666 close. |
| T-14698 | Operations records space recovered from disposable Sampo fixtures. Preserve user backups, logs, original checkouts and all other projects. |
| T-14699 | Verifier checks T-9983’s `d49f7a8b6a` against its parent and the later repairs. Never replay a conflicted revert blindly. |
| T-14700 | See the paired [lane measurements](BASELINE.md). Keep the option off until review and a full suite on a disposable sparse Sampo checkout. |
| T-14705 | Operations retains the stand-in checks. The actual trial is held. Require one isolated builder, a stopped process group and a separately verified return. |
| T-14706 | The integration owner corrected scope and step 3 by 20:10 UTC. The closer owns CHANGELOG.md. The builder should demonstrate both the retry summary and persistent failure cases. |
| T-14708 | Atlas verifier repeats its linked proof with `f54cff80a2`, including the old module identity. The prior 24 of 25 result is incomplete. |
| T-14709 | Review owner checks the revised T-14702 criterion against the actual median and tail thresholds and the explicit failure and budget exceptions. |
| T-14710 | Review owner checks the existing single-row tail fix in `ba4cd36bb6` and the repeated-row controls from `902f04ce85` landed as `b7990c19e4`. |
| T-14711 | Verify that 64.1 to 95.0 ms fails the median guard. Trunk uses 1.25 times the parent median. |
| T-14712 | Verify both near-budget parent cases in `test_pm_behind_checks`. A first green followed by red and two greens must yield different verdicts. |
| T-14714 | Test owner replays a delayed worker and a missing start separately. Collect the pool's decision text on the original remote host if it recurs. No production scheduler change follows from timing alone. |
| T-14715 | Test owner links the existing BehindChecks.slow_merge cases and the new repeated-row cases to the earlier missed regression. |
| T-14716 | Hook owner isolates environment identity on the same tree with each command spelling. Preserve command policy and require genuine environment equivalence before permitting reuse. |
| T-14719 | Integration owner checks the real cache path and independent tests of the three support files after T-9589. A missing helper cannot prove the repair. |
| T-14720 | Integration owner records a disposition for each of the 17 tasks. Keep T-5050's attribution problem and T-14668's invalid reversal explicit. |
| T-14721 | Verifier uses the new selection and boundary tests, then repeats behavioral proof without the missing helper. |
| T-14723 | Runner owner compares fresh local and worker results against `65553b153f`. Carry the module input and cache identity with both results. |
| T-14725 | Proof owner checks separate and joint insertions at `7ceac1824d`. Retain joint attribution and reject malformed reversals. |
| T-14729 | Proof owner runs both kept-helper cases and the same-command assertion at `794b2203cf`, then repeats the native close on the integrated tree. |

The 168 open local task branch names and object IDs were unchanged at 19:00 UTC. Check the 84 earlier clean applications for current review before proposing a train. Do not count these proposals as throughput.

## December 19 UTC · Recovery and merge evidence

T-8000 needs both historical review reconciliation and the stamped PID control. Preserve the prior boot's entries and live owners with unreadable process details. T-8045 already has 16abc255af. Its two historical regressions need genuine paired evidence, separate from T-8000. T-9633 has the requested behavior in f577db83c1. The unreleased changelog still described two finishes. The current implementation claims the result once and passes the named files to one finish. Verify all three criteria before granting credit.

T-5083 carries a conflict on 4ecaa46703. Preserve that lane. The current implementation has intervening rules for joined suites and resumed closes. Compare the original obligations against the current behavior, including changes in check membership and attribution of different failing cases. Retain the original branch until independent review and the native landing procedure resolve it.

## December 19 UTC · Three historical merge reviews

* T-9983. Direct merges ee16db89f3 and d49f7a8b6a covered custompanels and its tests. The later integration 73122489cf also changed callcards for cache admission, core for detached private-list errors, readme for decoded inputs, panels and panelhtml for drawn output, and three test modules. They form related protections, but those extra paths and the later repairs still require review. Preserve the retained lane and original target d49f7a8b6a. Neither historical transcripts nor the integration subject replace the direct merge receipt. A readable list containing the sample network kind broke export, and invalid JSON data could echo a private input. Both were reproduced in 4701.
* T-11454. The changes to cli, serve and blocked are necessary for distinguishing typed and runner blocks across the merged hooks behavior. Keep the window, owner and landing checks. The cap's own diagnosis does not grant pilot edits. The 175 checks at 4702 include actual cap and runner handoff controls. The scope explanation here is separate from any live scope or review record.
* T-11540. Retain the sequential edit and overlap behavior, trailer requirements and lock cleanup. The lane is gone. Three historical checks ran separately, while the combined command was interrupted. Require the actual combined run and complete hook coverage on the integrated tree. The additional T-12274 move controls protect review tier and do not supply T-11540 acceptance.

See [the six changes and reversal order](../DECISIONS.md). No branch closure or task credit follows from this local review.

## December 19 UTC · What passed and what can close

All results below come from isolated checkouts. No check changed a live task. The private reviews are review4620 and close4621 in the flow checkout.

| Work | Result | Remaining condition |
|---|---|---|
| T-13451, T-13454 | On f4d0b69c23, runs 4608–4614 passed the seven distinct commands covering 17 criteria. The groups ran 55, 63, 39, 14, 13, 5 and 393 tests. | Both returns lack individual acceptance and a qualifying merge. Keep the live records open. |
| T-13599, T-13600 | On the same tree 4615 passed 238 tests in 249.1 seconds, 4616 passed the two-lane case in 7.6 seconds and 4618 passed the timed 238 in 251.9 seconds. | The timed check met its 300-second deadline with 48.1 seconds left. Both children still require separate task evidence and parent sign-off. |
| T-8289 | The reviewer confirmed ancestry through ddd208fd93 and 9bed0e2cd3 on f4d0b69c23. After the extra receipt fix at 28feeef8c6 the eight original modules passed all 36 tests with Node available. | Include the additional budget paths in the new checks. Keep the retained lane, retry limits, independent review, affected checks, UI and backlog requirements. |

The host c7ef3e4c29 delivers 4c49d4ae64. Its second parent is seven first-parent commits past 8262819c5e and fourteen past 8420222535. Those two merges are ordinary branch merges. Only 1 of 7 and 4 of 5 original file changes respectively match both blob IDs and modes in the historical delivery. The host verification is for T-13460 alone. Neither historical member satisfies lanes._reviewed_train_change or register_hand_merge. A new whole-suite pass does not establish who accepted either return.

## December 19 UTC · Independent checks for T-13455

The underlying fixes f935b5f7c7 and 16d62c8c2d for T-13451 and T-13454 are in 18ffd0da58 and 3a8b782e44. Seventeen criteria require seven distinct commands. The private trunk4582 review maps their exact selectors. Obtain real coverage on the release being credited. Keep the two returns intact.

The separate merged4582 review reconciles the other half of T-14235. Batch 14 at 4c49d4ae64 is reachable through c7ef3e4c29. All four required closes remain outstanding. T-12980's retained tip is 8b8863a0db. The research merge 5a00f18848 has a different second parent. T-12261 has open review findings. T-12137 and T-12311 still require their dependencies and new checks. The old T-13477 checkout remembers 6e73c3ae56. Its landed replacement 00ed65918f differs in a test. Review both trees before disposition.

Do not run the earlier primary's unscoped merged sweep on named tasks. Use only the new named path after verification, check lock contention, original IDs and the final task states separately. An empty list after delegating work is insufficient. The two reviews are static. No live close, approval or external action occurred.

## December 19 UTC · Resolution candidate from 9bed0e2cd3

Both c5ba85a1e5 and 9ced46a795 are ancestors of the private resolution. They share original tree 397ab3fc6c and have one delta. The integration checkout at 18ffd0da58 still lacks that ancestry. At 05:55 the native eight-module check passed 36 tests with Node available. Recompute the full affected list, include the UI command, review the final source and confirm check coverage on the exact landing. See [the source and proof decisions](../DECISIONS.md). The unfinished checkout remains intact. A new release and the separate backlog procedure are still due.

| Finding | Resolution |
|---|---|
| Placement | Retain the Louhi placement examination. A fresh command-line project needs independently collected pairs before using a promoted route. 0f20d1963a also covers time spent getting a GPU turn. |
| Retries | The first failed smoke call ends that invocation. One serial fallback is available before a stack lands. No retry follows a late failure after landing. A lost scratch tree gets one rebuild, a moved trunk up to two close reruns and a busy lock up to three retries. Recovery still checks the breaker. Preserve the bounds and actual evidence in the task at authorized disposition. |
| Pricing | Preserve the per-role receipts and count one session once. 8b2234607d recovers review cost counters from a prefixed result line. |
| Alias recognition | The rendered page test checks both historical command names, repeated whitespace and boundary controls. |
| Missing assignment | 5c3adf8850 covers a pre-write disappearance. Keep the pool, doctor and core consumer tests, the second read after parking and the reassignment check. |
| Shadow evidence | Keep private project discovery, isolated task state, exact builder usage and reviewed-tip evidence. Unknown costs and absent comparisons stay unknown. |

T-14366 contributed four independently checked changes without a bulk import of the original branch. T-6936 and T-8561 similarly have specific private fixes. Preserve distinct original reviews and approvals. A rehearsal of the two-lane test in T-13599 and T-13600 passed. The two larger commands including the separate 300-second timing test remain due. A duty-cycled CPU is unsuitable for that measurement.

## December 19 UTC · T-8289 and expensive verification paths

The earlier T-8289 review at 6ca2a1ef6fba recorded seven objections. The private static review next4491c/REVIEW.md on 3a93121b49 located the original Sampo events near ledger byte 188117796. It found implementations for all eight behaviors. The follow-up adds coverage for a missing rendering case. This remains an independent comparison. There is no new approval or verified original merge.

| Brief | What to preserve in the resolution |
|---|---|
| T-5062 | Both old command names and repeated whitespace in site/genesis/genesis.js. Run the Node-backed page test at a02bb3c635 or later. |
| T-6071 | Local card usage, reviewer, fixer and rival accounting. Keep the launch IDs and unknown-price treatment. Do not restore the older second event. |
| T-6464 | Keep remaining-time limits in cli.py, place.py and models.py. Include the Louhi placement adoption checks. |
| T-7455 | Record the first failed smoke call as the end of that invocation. One serial fallback for a failed unlanded stack, one lost-scratch rebuild, up to two reruns on a moved trunk and up to three lock retries are the separate boundaries to prove. Keep the recovery breaker. See test_breaker_repeat_loops, test_lane_land and test_train_worktree_gone. |
| T-7831 and T-8012 | Retain the re-read assignment checks in serve.py and the consumer tests for core, serve and doctor. |
| T-7981 and T-8005 | Keep the child-project initialization and parity accounting tests on current code. |

The broader comparison at 18ffd0da58 uses the union of the original 21 paths and the 18 port paths, compared with 1234300266, the original parent. It covers 23 paths, 1,244 Python modules and one UI test, no omitted original test modules or skipped paths. This includes intervening edits in those files. The older 478-file selection used different inputs. The private affected4492.json has SHA-256 a0d8b0a75d0a290568beebdbab61b011f920b69a4120494325fe351583310d15. Check the signed-off candidate again, including every resolution edit. Check the runner's verified module list and the UI diagnostic separately. Require the actual landing and an independent backlog audit before settling T-14235.

T-13599 and T-13600 share the original three commands. Fixture repair 055099a39d and the fresh train test at 62257f2f8b survive. The historical 229-test run reached 199.6 seconds at c865bf0f37. Keep the separate timed command and the live landing obligation. T-11617's selection and automatic evidence changes extend the historical scope to hooks.py and cli.py. Require review of both and preserve the retained builder edits.

## December 19 UTC · Existing work tested in isolation

| Brief | Test evidence | Limit |
|---|---|---|
| T-8289 | Run 4484 passed 33 tests in 8.507 s across the original eight modules and the audit failure case. | Direct unittest evidence leaves the conflicted checkout and the original integration obligation intact. |
| T-6479 | Run 4485 passed all 110 placebench and Louhi model tests in 105.450 s. | Synthetic evidence only. No real inference or routing change. |
| T-7661 | Run 4486 passed 261 cost tests in 167.188 s. After the fixture fix, 4487 passed ten affected tests in 6.096 s without the nine warnings. Run 4488 passed 35 VsNative tests in 20.111 s. | The duplicate shared reply now has two independent expected prices of $0.0025125 and $0.0008375 across the two named lanes. The third distinct reply remains unattributed. Require native delivery checks separately. |

Run 4483 also passed 50 adoption and reply identity tests in 23.809 s. Counts overlap. These runs do not change task state, grant reviews or merge original refs. Private outputs are addressed by `.fm-scratch/green<run>.path` in the candidate checkout.

## December 19 UTC · Private hand4431 evidence through 74a7229e3f

| Sampo tasks | What remains after targeted checks |
|---|---|
| T-8999, T-10723, T-10453, T-7908, T-9177 | Reconcile T-14235 first. T-8999 step 3 names lanebeat.py while the implementation is in recover.py. Verify its heartbeat behavior and correct the evidence. T-9177 needs current review on d371509a57, which differs from 909479fde2. No draft can prove those requirements. |
| T-12175, T-6483, T-10994 | Exercise job completion from an independently observed process result. Repeat the full commitment and sync suites. Keep the separate capture and past review findings until the current tree satisfies their criteria. |
| T-10666, T-10777, T-9039 | Verify the expansion and parser changes independently. T-10777's actual merge 215e6a49fb changes only doctor code and tests. Resolve the older UI attribution before taking action. T-9039 needs an applicable interpreter and remaining proof. |

## December 19 UTC · Recheck of ten existing merges

The private hand4368a and hand4368b reviews compared e8f6cb8a1d and ce738a1879, including earlier returns. All ten merges are ancestors. Each disposition below keeps the current review, effective dependencies, acceptance checks and native delivery proof separate. The fifteen source and test proposals have been integrated on the private branch in small steps. See [the decision record](../DECISIONS.md) for the added controls and follow-up fixes.

| Work | Result and next action |
|---|---|
| T-10506, T-11199 | Retain the existing implementations. Verify roles, cookie and org boundaries on the final revision and refresh any missing reviews. |
| T-10510, T-10515 | The branch fixes report and presence integrity, stops repeat stream failures and checks the filters. Require the protected source review and real served surface checks. |
| T-12429 | Worker routing now accounts for borrowed browser setup and failed eligible remotes. Refresh remote capability evidence before using a live worker. |
| T-9589 | Existing merge 34e88fbf59 has no earlier return in this review. Verify its proof, surviving behavior and required close fields separately. |
| T-12070, T-11534, T-10499, T-8455 | Prior returns predate later changes. New tests found gaps in result handling, test markers, retrieval, pre-review, task identity and train waits. Require current evidence after the repairs. |

The dependency snapshot at hand4350b was incomplete. T-13455 explicitly folded into T-14235 and remains an effective wait for 60 open records at the last count. An empty list of other readiness issues is insufficient for dispatch. See the T-8289 analysis below. No original return, current review, task status or approval was replaced.

## December 19 UTC · Interrupted operations at 1ff3ab19e6

At 00:35 UTC I checked the Git metadata of 788 linked Sampo task directories under foreman.lanes. Private interrupted4282.tsv covers the 38 operations found there. Thirty-seven merges remained open. Twenty-nine had unmerged index entries, five had staged changes alone and three also had edits outside the index. The other operation was a revert with five staged files and no unmerged entry. Seventeen of the 38 had both tips reachable from integration, 18 only the requested incoming side and three only the current lane side. Reachability cannot establish that a hand resolution was preserved. The recorded branch differed from the directory name for T-8128, T-8591 and T-9977. All three matched their actual brief metadata.

The conflict4283.tsv comparison at 00:37 covers 71 conflicted files in 29 lanes. Exactly three files on the pin matched stage 3. The other 68 differed from every recorded stage. On disk 54 files contained markers, 12 matched no exact stage and showed no markers, and five matched a stage. Marker-free content is not conclusive proof of resolution. cli.py and train.py accounted for five conflicts each and core.py four. Recheck the branch, operation head, index and files before attempting recovery.

* T-10281 has both parents in history but 55 staged files and seven additional lines outside the index. All five test inventory keys in those lines have counterparts in current test_train.py with revised explanations. Preserve this worktree. Test ReadyClashHung and HeldConflictRecorded, including the unrunnable-Git case missed by its older selector.
* T-10566 has 75 staged paths and seven further edits. The present branch already has the seven verbs. Review residual configuration handling independently. T-3249 still has separate test seed edits and unresolved review concerns. Compare the staged side to the incoming merge where appropriate. The 13,835-path diff from its old tip shrinks to seven paths against that incoming side.
* T-12427 has a resolved but uncommitted revert of 266c1f5c0c. Its three criteria all appear checked. The December 12 scope restoration calls for the training filter and citation ranking that the review round removed. Existing integration still explicitly tests for synthetic samples counting. Check both downstream behavior and the contradictory test, and preserve the interrupted checkout.
* T-8620 has a staged delta of one test file against its incoming side. Current tests already exercise LRU and context changes. Compare missing content-identity and failure handling before any credit. T-6738 has a four-file delta including older flaky reporting, now in runflakes.py. T-10332 is missing the proposed test-digest card. Its old second criterion already failed. A fresh review of execution confinement and the 10,000 historical matches requirement is still due.

## December 19 UTC · Uncommitted work hidden behind base tips

Private audit reviews4195 pairs all 3,703 Sampo rows with original task headers. Of 705 review hashes, 703 resolve and two are missing (T-6714, T-7479). Of 744 matching local task branches, 324 point to the recorded base commit. Those include 127 different review trees, 32 equal trees and 165 without a usable comparison. This group overlaps earlier counts and includes branches that are already ancestors. Searching only the inventory misses 65 of the 127.

Excluding 35 reserved, cost-related or non-planned cases, 89 had scoped source or tests. Of 1,494 compared hunks, 580 matched the earlier input, 200 matched the reviewed output and 714 were ambiguous. Four oversized file instances were outside that comparison. All scoped original inputs were present in 22 cases. Ten included both source and tests with no extra recognized code paths. Use the last verification tree and objections in addition to the review stamp. Port the still-relevant behavior into current code and test it. Do not merge an old full snapshot or count the port as a merge of the original branch.

The active4192 review covers 12 active cases with six of 33 criteria and 18 of 36 steps ticked. T-11517's historical merge is 1b8204ca16 with fda3c78d55, not its inventory base. T-6829 has no first-parent content delta. The eff4191 review found that the earlier selection draft omitted direct selectors and the lens draft could expire a manual cut or substitute hash buckets for every fourth eligible lane. Withhold both shortcuts.

## December 18 UTC · 23:41 reconciliation on 1ff3ab19e6

The read-only comparison counts 3,703 open tasks. There are 1,612 planned, 1,623 captured, 236 active, 138 blocked, 68 verifying and 26 deferred. The inbox overlaps this population with 866 entries, 860 lacking acceptance criteria. The 169 unmerged task branches count references separately. Three previously detached checkout entries disappeared since the inventory export. All three object IDs remain reachable. Five lock records changed with no branch tip change. Cause unknown. Preserve T-14359 and its unresolved index. Refresh the private inventory only at a stable publication boundary.

T-6052 now has partial historical coverage. T-7661 has overlap and anonymous-row controls. T-11563 has a paired scripted provider. The [baseline](BASELINE.md) distinguishes these results from independent task verification. The real paired trial and T-6479 evidence check are still due. No mass transition of captures, hosts or member tasks.

## December 18 UTC · 22:51 reconciliation on 542f0709f4

The protected release is still pending. At 22:51 the review branch had 29 additional commits including the documented reversal and reapplication. This count is separate from both task receipts and merged original branches.

* T-14359. The six conflict blobs and four divergent commits were compared separately. Surviving equivalents and tests are in conflict4054. No returned tip, no replacement of the actual interrupted merge and no approval. Preserve the original.
* Intake. inbox4055 proposes 16 contracts against original brief digests. The first four and eight subsequent changes are on the repair branch with tests. T-6052 and T-11563 remain measurement work. T-6479 and T-7661 need evidence checks. No automatic acceptance or inbox deletion. Of 866 captures, 860 have no criteria, four have prose alone and two have runnable criteria.
* Waits. The 42 raw cycle holds are T-5278 and T-5279 with 40 downstream tasks. Both are members of T-14671. The projected host graph has zero cycles. Do not remove the raw edges or auto-start discovered applications. Of 1,072 nondeferred members under 217 hosts, 274 have a scope and complete positive runnable-check count. T-5121 is upstream of 26 hosts and 140 members. Other approaches overlap.
* Existing integration. Of 247 verify-existing candidates, 138 are planned or active outside another batch, have no listed dependencies and have every criterion in the restricted named-test grammar. Of those, 95 show all recorded steps checked. None of those filters proves behavior. The leading review set is T-5121, T-9983, T-5083 and T-8000. Recheck the exact source, tree, complete native proof, recorded scope and actual acceptance before publishing any result.

## December 18 UTC · Fresh proof and remaining boundaries

* T-13699. In exp4012 the first patch proved 3/3 hunks, but the successor's mocked failure included a literal zero-test report. The native judge properly withheld credit. Replayed 13f6ec1a8e and e6037de100 separately on an isolated export of c9e80a09c8 with both reversals and a byte-for-byte reapplication check. In exp4043 the unchanged native task_prove_hunks controls and mutations proved 3/3 and 1/1 respectively, with no skips. The new successor test uses actual stdout and stderr. These are isolated proofs. The live ownership and history range are still unresolved.
* T-13713. The direct undo and re-landing tests passed. The older source cannot be reversed cleanly through 84f611881b. Preserve that limitation. The builder and dependency behavior at 5aa6693b32 is separate.
* T-8610. In private board4004 Chromium returned success with two identical hidden panels. Discarded that run. In board4005 I loaded the real Board CSS, script and mount in the normal modern Board view with synthetic events through board._guard. The light and dark viewport digests began 4e817deeccde and fa049969220c. Both showed exactly one allowed command, one refusal and no old or new probe. The browser had a private network namespace. Native task evidence and a lesson are still required.
* T-13451, T-13454, T-13460 and T-13477. The private deps4006/selectors.tsv joins 31 criteria to 20 distinct commands. Neither host proof nor a close of a sibling grants the first two individual receipts. Eight orchestrator paths changed since the prior evidence. The operator objection remains open. Keep the review and verification obligations.
* T-9177 and T-8615 still wait on folded prerequisites. T-12813 keeps paid profiles to a single call. The broader retry criterion and T-11403's live utilization trial remain open. The plan4007 review and its candidate tests do not confer approval.

## December 18 UTC · Remaining 44 refs at e9ebb13ff7

This completes the **review** of the 169 unmerged task refs in the snapshot. The final group covers 26 outside the active task index, 17 without a binding and one acceptance mismatch. These 44 span 472 distinct unmerged commits, 546 changes across 281 paths and nine linked checkouts. The private missing3960/outside directory holds evidence.tsv, all-paths.tsv and the interrupted merge stages in 14359.json. Each tip below was compared again with the branch before integration. File locations refer to e9ebb13ff7.

Three partial ports, 14 prior ports needing verification, 11 splits, 13 holds, two dependency blocks and one preserved conflict. No source ref can be counted as merged on this evidence. Separate work still needs independent behavioral checks and exact-tip review.

| Task | Source tip | Fork | Paths | Priority and action | Evidence or next check |
| --- | --- | --- | ---: | --- | --- |
| T-12969 | dfb0096b807d | 13c964c5db58 | 7 | P2 verify port | The status observable was adapted with T-14264. Validate sampled waiting lanes, approval counts and measured context against a fresh board fixture. Keep stale screenshots and cache code out. |
| T-14292 | a3f9f5355f24 | ceeb51a365ab | 106 | P1 split | The prebuild mixes 92 commits across 106 paths. Separate still-missing card fixtures from execution changes. Require review of any audit severity downgrade or automatic respawn. |
| T-14359 | f70a44140e45 | e266fa4cac6d | 7 | P0 preserve conflict | The interrupted merge has six unresolved stage blobs and four divergent commits. Only the T-13142 patch is identical. Reconcile every acceptance item independently. Do not abort, finish or credit this merge. |
| T-14438 | eb9727005474 | 6e694e908bfa | 6 | P1 verify port | lanes._pm_relevant at 17655 already narrows conflicts against an actual tip diff and retains ordinary reds. Cross-check T-14437 and T-14439 before taking any quarantine policy. |
| T-3270 | c52db5fd11dc | b74c79ee40d5 | 3 | P1 verify port | ambient.run and _no_verdict already distinguish aborted and failed runs. Recheck matching environment, gate identity and edit freshness before any reuse. |
| T-3288 | c217645a830e | 81de6117ebb5 | 15 | P3 split | Legacy clfrag.py and fragment-fold helpers are absent on this path. Test current changelog deduplication and per-task ordering first. Preserve existing history. |
| T-3360 | 58d5436f70f8 | 6b2d2f5c321c | 7 | P2 verify port | bd62f2d9e4 and successors supply Monitor routing and denial coverage. Verify the present Python and native parity fixtures against invalid input. |
| T-3363 | 862eed1142ea | 92be1e7b9a46 | 4 | P2 split | The lazy import expectation uses historical stdlib names. Measure current startup cost and deferred imports before restoring any. Preserve the portable interpreter directive. |
| T-3507 | 8e88c6af6b15 | 8b61cb1082cf | 6 | P2 hold | Old cleanup helpers would delete scratch and exam material. Require dry-run ownership, active checkout, symlink and retention evidence before considering removal. |
| T-3538 | 63a268021db5 | 14cfdd65690e | 4 | P2 hold | Old shell parsing and guard fixtures touch shared policy. Compare comment and heredoc cases in the current parser before any privileged decision changes. |
| T-3858 | 896362f8655d | cb9cbaf10b02 | 23 | P2 split | skillroute.route and measure exist at lines 80 and 90. Compare their precision and prompt size against historical skill and playbook injection before porting. |
| T-3926 | be0e655f4e38 | 980336296966 | 15 | P2 verify port | A project-scoped reboot record already replaces the mixed lane. Recheck corrupt and dirty records in isolation. No broad signals or automatic wake. |
| T-3954 | 221efe3f4b97 | 5f15795e565b | 5 | P1 verify port | core.ready_parents at 10498 computes split readiness. Validate open child, passing parent and refused parent cases. Readiness never supplies closure proof. |
| T-4865 | 907b1c71efaa | 32c967bb6d6a | 9 | P3 blocked | Blocked on T-4767. The WIP adds unchecked overrides. Preserve independent ownership and gate evidence before considering any waiver logic. |
| T-5088 | 8924352a60d7 | 39f7aa73c5a2 | 13 | P2 hold | The existing recovery explicitly excludes replaying a live guard. Keep the current native fallback and compare historical denial cases offline. |
| T-5379 | f8424c7a5668 | 484e4284ee4e | 6 | P2 hold | 29 commits mix environment parsing and hook semantics. Reconcile chained working-directory and module-name fixtures against the current trust boundary. |
| T-5593 | ddc0682bc523 | 00156b3644af | 12 | P2 verify port | friction._ANSWER_CODES at 184 recognizes a single wait timeout without masking usage errors. Verify newline chaining and denial propagation. Queue visibility is separate. |
| T-5730 | 2539b3129f61 | 6e5f75357e39 | 6 | P2 split | Keep the loaded hook benchmark separate from runtime changes. Reproduce p50 and p99 only on an isolated host with a bounded load and cleanup proof. |
| T-5831 | 0b438d1ea0ad | b7f27931860d | 6 | P2 hold | Planned with T-5766 dependency. Reconcile brace expansion bounds, alias handling and marker parity against current policy before considering the 22-commit chain. |
| T-5859 | fae255c50b6c | 164767741f04 | 8 | P2 blocked | The stopped builder proposes model-based hunk resolution in train. Preserve deterministic resolution and verification. Require measured quality, time cap and conflict safety on isolated fixtures. |
| T-6159 | 415eb2ad7ce4 | edfdf46c8314 | 9 | P1 partial port | 6f4c27a1a7 covers selected changes. The new filter preserves a genuine failing check over unusable commands. Verify actual reading of working blobs separately. |
| T-6237 | da5a924eb643 | 6cb83238f220 | 15 | P2 hold | A stopped builder mixes guard, parent supervision, lock grants and worker restrictions in 33 commits. Recheck process ownership and lost-parent cleanup separately. |
| T-6602 | 19bcc3317896 | 908979dc4053 | 10 | P1 hold | CPU constraints must never claim a shared shell. Test cap aggregation and process ownership before enabling any scope change. |
| T-6676 | f6d5fa608e18 | 0b345413b208 | 19 | P2 verify port | Retain the single-lane argument and README checks as scoped by T-11449. The two historical commits include unrelated broad test-selection changes. |
| T-6688 | d1ab7690e392 | edfdf46c8314 | 12 | P3 hold | Planned with four dependencies. The implied-note and spawn helpers are absent on this path. Prove consent, dedupe, no silent clipping and explicit cost limits before adding new work. |
| T-6718 | 3fcecd7ab850 | 6f55c5dc8d03 | 9 | P2 verify port | The scoped recovery selects the supply diagnostic. Verify actual wait-chain output before any extra patch. Preserve preflight and shell rewriting policy. |
| T-6720 | 0f3c1b6df432 | 411e87d4ae73 | 5 | P2 hold | Prior recovery replayed seven checks. One historical command expectation conflicts with current protections. Reconcile computed-name and subshell policy before reusing cases. |
| T-6815 | 6389f7d7904e | 07c561eaa886 | 26 | P1 partial port | fd1cf3b7ba streams CSV and rejects surplus cells. The original mixed branch needs separate review. |
| T-6843 | 12ddab708a0e | 905de0c0ab79 | 12 | P1 verify port | lanepilot.py 388 rejects empty findings for changes. auditrun.py 591 and 666 distinguish refused reads. Check actual refusal and escalation cases before importing any extra critic calls. |
| T-6869 | 4800ec9ddd32 | 0fca19b1fcbe | 8 | P2 hold | Stopped build combines environment handling, guard input and train behavior. Keep startup-file protections and compare literal export diagnostics in isolation. |
| T-6925 | 062cef1f9e3a | f3ab7b6451dc | 7 | P2 hold | Ward changed under T-7479. Preserve host process protections. The old 15-commit chain needs a separate parity review. |
| T-7368 | c0423103f2fe | edfdf46c8314 | 12 | P2 hold | The WIP includes service lifecycle and reviewer scratch rules. Require isolated service ownership and bounded resource validation before any live activation. |
| T-7592 | c9e8759ec63d | 82992ef9e4c3 | 3 | P1 verify port | Historical fixtures cover held-lane resume and child pool shutdown. Recheck both on synthetic workers. No operational signal or restart follows from the old close marker. |
| T-8274 | 6ec9fbb84f22 | 02125930595c | 12 | P1 split | Separate edit-count validation from bus and guard policy. Compare real path identity, FIFO, non-string and directory fixtures against present file-tool checks. |
| T-8288 | fc27a3ec1f1c | 01616902bee0 | 18 | P1 verify port | Current integration retains a hard ceiling and ownership. Reconcile T-7964 and independently test the fix-window lifetime, caller identity and cleanup. |
| T-8299 | 4a221801521e | 07c561eaa886 | 7 | P1 verify port | Keep T-7162 tip chronology and present lease checks. Compare the old leased spelling and runner identity cases independently. |
| T-8309 | b5e12f884994 | f25875b55e20 | 12 | P2 split | Isolate T-9140 reminder and parked-task reporting from changes to tracked incident notes. Preserve user data and refusal reasons. |
| T-8323 | 49cc1b1410c2 | fa3fcd74c18a | 4 | P1 split | The historical checks assert skill phrases only. Test actual cache reuse, per-task criteria, disjoint batching, cost routing, aggregate local limits, interrupted resume and exact verified promotion. |
| T-8341 | 4f6baeb23fc9 | 10d0c1a4043a | 9 | P2 split | The conductor-line and legacy path shim need a current multi-session identity fixture. Do not infer authority across sessions from a display label. |
| T-8374 | de3d08b6a7af | cf3e79618ab2 | 18 | P1 split | The stopped branch proposes closewriter and report normalization. Preserve existing independent checks. Prove malformed output and duplicate lines cannot write or overwrite a close. |
| T-8390 | fbcd1f6a6c79 | 6f55c5dc8d03 | 3 | P2 hold | The old test insists on keeping a stale oversized brief. lanes._drop_stale_brief at 8278 and its call at 13679 deliberately remove it before a refused rewrite. |
| T-8398 | e003bcbcb474 | 9060bbf7f5d0 | 18 | P2 split | The old mail and event helpers combine stage reporting with sending. First check read-only event mapping, malformed recipients and truncation. No outbound action. |
| T-8403 | 963061fa29c7 | 6f0db4a2f555 | 12 | P1 verify port | Current integration retains one writer and bounded backlog behavior. Recheck held queue lock, scope ownership and failed runner acknowledgement independently. |
| T-9049 | ea40ee60bdea | 6b39f343e555 | 18 | P0 partial port | 18f64e5b9e holds failed HEAD reads and checks distinct commits once. Recheck close gates separately. |

## December 18 UTC · Review against 9e63f0379c and subsequent ports

The recovery inventory had 169 unmerged task refs. This review examined 125 in four disjoint categories. The remaining 44 consist of 26 outside the active index, 17 unbound and one acceptance mismatch. These are existing refs, not 169 additional tasks. Preserve all original refs. A port does not establish ancestry for the source head.

| Group | Result | Disposition |
| --- | --- | --- |
| 10 stale returns and 4 matching returns | No current tip incorporated at the review pins. Only the older returns for T-10438 and T-12888 were ancestors. | Port the T-11390 capacity and session changes, the T-12366 cleanup guards from T-11532 and the background poll part of T-13147. Do not copy process-group reaping or waive checkout occupancy. |
| 45 changes requested | 15 exact returns, 8 stale, 22 missing. Nine change requests still name the current tree. T-6936 and T-14367 still carry requests even though their latest reviewed tips match. | Isolate T-7217 from T-8370, T-4305 from T-6736 and T-7029 from T-8272. Require new evidence after edits. |
| 66 missing returns | 23 verify earlier ports, 22 split, 7 policy holds, 5 proof holds, 3 mirror only, 3 excluded control changes, 3 selected fixes | Port T-6445 from T-6824, the run-batch subset of T-9076 from T-8415 and T-5959 from T-13604. No recovered task or review status from overlap. |

The exact-tip evidence stays private in queue3917/returns-full.tsv, queue3917/new/technical.tsv and missing3960/evidence.tsv in the repair checkout's scratch folder. The Claude lead reviewed 15 user requests plus 10 reserves. T-6568 exceeds the requested per-test runtime and T-8911's selectors need positive discovery counts. For T-11404, test_lanepilot_fix.RelayCap and FinalRecovery exercise the recovery itself. T-13850 records deferrable issues on the task by default. Keep missing reviews and actual accept refusals visible. T-8617 now has an end-to-end archive mirror refusal and repair fixture. Check valid archive moves separately.

The 14 lost census subjects in the next section all have registrations. In 144,066 non-builder Sampo Bash events over 14 days ending 21:03, the reader went from 19,545 to 19,633 observations with 90 added, two removed and one reassigned. Across those 14 subjects the total moved from 24 to 29 observations, five to six subjects seen. A use still does not prove success.

## December 18 UTC · Review after the reboot

Trunk a11b2f6234 has a pending interrupted verification for T-10858. Candidate d74df18ba4 has the subsequent recovery fixes. Keep approval and verification separate from code integration.

* T-8045 and T-9633 have existing changes at 16abc255af and f577db83c1. A 45-test screen covered the recovery journal, background routine, named-file commit and T-9983 CLI. The first two briefs were planned with one and three criteria. T-9983 is already merged via d49f7a8b6a with later protection in 76ef290c19 and 73210f5812. A third criterion and a clean dry preview still require the real close and linked receipt.
* T-1217's eight original UI failures were isolated in T-13662. Compare b6ac9c7cf5, 18d47ed67c and a1945d235c. The UI subtree matched green 99bb2d70ce at review. Obtain fresh acceptance and visual evidence. T-4097, T-10452, T-12250 and T-12639 have targeted changes. Keep T-10456's uncommitted worktree untouched. T-11000's additional file map protection does not satisfy its separate base-green requirements.
* T-8724 log lines 32–45 show 14 unrelated command requests folded into the away command. Thirteen scored 0.83 and one 0.92. The separate T-13978 consolidation covers away only. The census skips dropped subjects, so these requests cannot recover automatically. Compare the related handler tasks below, then check registration, actual calls, command reachability and user need before any reopen. No historical status changes or duplicate credits.

| Source and subject | Related work or next step |
| --- | --- |
| T-8728 backtest, T-12849 backlog | Check T-12852 and T-12850 for guidance coverage. Usage frequency and handler reach are separate questions. |
| T-10804 automations, T-12506 anomalies | Follow T-12509 to T-13976 and T-12507 to T-13979. |
| T-8732 bench, T-10656 canary, T-10658 ci-watch, T-10660 claude, T-10663 claude-bench | Match each command to the current implementation and its safety constraints. Do not trigger it from the census. |
| T-10987 clauses, T-11069 code, T-11071 codemod, T-11075 complete, T-12503 accounts | Verify operator guidance and routed callers separately for each name. |

## December 18 UTC · Additional history on a11b2f6234

* T-13140. The multibyte fixture at 415eb2ad7c and 7e48eb0bed emitted 24,036 and 924 bytes against 24,000 and 920. At 002295d829 and the integration pin it emitted 23,896 and 780. Recheck test_lanes.BriefCarriesCode and the whole task before credit.
* T-6009. Seven private LaneMemory checks covered child-only protection, retaining tighter limits and disabled controllers. T-6691 is the recorded host. Preserve the opt-in and verify the original group and batch ownership before settlement.
* T-13451 and T-13454. At d52f51d70a a replacement plan inherited obsolete acceptance criteria. A shape count was 15 against 16 and two guard fixtures retained PYTHONPYCACHEPREFIX. Independent replay passed the corrected behavior at f935b5f7c7 and 16d62c8c2d respectively and on the integration pin. The T-13460 wrapper still spans incompatible work. Recheck original groups and keep separate receipts.
* T-13766 has no ready branch delta at 7690f40f0a. The isolated overlap and record-loss fixes require a representative ten-minute lock measurement. T-11517 still needs both scanner engine and report checks. See [commit and rollback notes](../DECISIONS.md). A port, a recovered test or an inherited historical fix confers no new merge credit.

## December 18 UTC · Three additional returns

The ports3820 review used 3113b4f56d. T-10005 already acquired the slot before discovery in all five observed selectors. T-10427 lost previous runner charges when the feature name changed. T-10438 could accept a failed child's verdict and could log a builder relay that was never recorded. The latter two received selected corrections and controls on the repair branch. Preserve the original branches and their review requirements. See [decisions](../DECISIONS.md).

At 19:35 UTC the task scan found 3,703 open briefs, 873 inbox rows, 451 unmerged references across all categories, 936 worktrees and 25 linked obligations. Six tasks had closed since the inventory at release 3750 and two follow-ups arrived. The five new inbox contracts for T-11560, T-14108, T-14419, T-14443 and T-11142 have runnable checks and clean finish previews. Of these T-14443 passed a live finish. T-14108 failed mutation verification. T-11560 needs the new reader coverage. Review remaining changes and prove their hunks individually before closure.

## December 18 UTC · Three returns and six queued fixes

The primary stayed on 99bb2d70ce. Compare the private returns3768, small3767 and queued3766 reports and the [individual decisions](../DECISIONS.md) before any transition.

* T-6630 has ten unstaged changes at ea4ce57b0b. The late sandbox denial correction is on the repair branch. T-14359 is partway through a merge with 7ac5fe1ef4 and has unresolved cli.py and train.py. The promise fixes are separate. T-7678 has conflicts in fmguard.py and test_guard_sampo.py against 1d9d360b89. The unstaged import adjustment would duplicate 2cbc95b23d. Clean package discovery found all 75 cases. Only the alias classification fix was selected. These three tips have not been merged.
* T-8261 and T-14275 reproduced the cleanup exception on 567058e2b7 and a second missing-branch alert on cb7b7d2881. Tests from 826ceb382e and 2e2d3ca061 failed before and passed after each change and at the primary pin. All three declared commands passed. T-8198's independent ledger fixture produced first-pass and landed counts of 1 and 1 instead of 1 and 3 on d2852b5627. The same fixture passed at 16b45a4c27 and the pin. Preserve the shared T-8453 attribution.
* T-14302 gave zero planner calls and a scratch directory refusal on 087b6cdebc. The first isolated attempt at the pin skipped because the filesystem root was unmapped. Discard that result. In private homes with a mapped root, empty runtime and a writable temporary parent, the original still failed and the pin made two calls and zero lane starts with no skip. Both T-8198 and T-14302 passed their original commands. All four private dry finishes returned an empty list. A live result needs a new check against the actual brief and current proof.
* T-9059 and T-10428 have five and six associated commits. Original selections passed but additional refusal, model integrity and timestamp checks failed. Keep the extra tests with the candidate. Budget exhaustion remains a stop. Neither plan covers every affected path. Reconcile the actual scope, task ownership, shared history and regression evidence before any finish.

## December 18 UTC · 17:39 selective integration

* T-6816. The older aa26f4c17c and 89738d0a99 have 19 paths under review. Existing ports cover T-5627, T-5629, T-5630, T-5632, T-5635, T-5636 and T-5646. Four of those needed further fixes. Six private controls passed before and after. Retain the lane marker and the loopback boundary from cecb90ca15. T-5653's remote-model demand remains open. See private maps3693/report.md for all eight children and the [checks](../DECISIONS.md).
* T-8991. d5e7418852 precedes e29564663a. 61c36c3671 added a missing-score check. Retain the current explicit, zero-model-cost comparison and independent review gate. The old path could continue after a scoring error. The stronger checks in this batch cover ranking, the pick, worker search and the weekly shadow comparison. A score never grants review. Ordinary picks without distinguishing inputs keep their separate policy. Neither historical line earns a merge receipt from these ports.

## December 18 UTC · Three lineage checks at 17:05

| Task | Evidence | Disposition |
|---|---|---|
| T-10445, T-11632 | Two refs at 3ee3325046 contain ten commits outside 301249688e. The review of 86ef4ae697 predates the final path correction. | Port reporting and proof controls only. Keep review and self-change holds. No original tip credit. |
| T-11272 | fmguard.py and test_guard_writer_index.py at 9f3fc44fa6 match integrated 33f4dcb659. b7a030d350 and 632fe085f7 add controls. | Retain the stronger version and the existing closed record. |
| T-11385 | b80d7263e1 precedes the false-success repair b9d68002c2. A reply tied to invocation bytes does not independently demonstrate execution. | Keep worker passes out of the cache. Recorder, sampled local comparison, durable revocation, invalidation, forgery and repeat controls still needed. |

The private history and checksums are in .fm-scratch/fixes3664. [Decision record](../DECISIONS.md) includes the negative controls.

## December 18 UTC · Six older conflicts on 9021e782ae

Only two original tips reached the build. Five independent fixes from this review passed targeted checks on the repair branch. The original resolutions have separate obligations. See [test outcomes](../DECISIONS.md).

| Resolution | Evidence and disposition |
|---|---|
| T-11449 / T-6676 | Two unique commits through f6d5fa608e. Retain single-lane argument checks and the README link. The refused original remains unmerged despite its old done status. |
| T-11451 / T-6718 | Two unique commits through 3fcecd7ab8. Port only the supply diagnostic. Changes to historical shell rewriting and preflight policy remain excluded. |
| T-11547 / T-6827 | 15e3489a98 and daed6796c3 were followed by ba958daad6 reverting the work. c35894054a retained root-owner tests. Keep the two PID corrections separate from the missing production logic. |
| T-11549 / T-6925 | 15 unique commits to 062cef1f9e. Ward policy changed under T-7479. The repair ref still points at aca5d98e6c. Preserve the current guards and review the policy separately. |
| T-11458 / T-8299 | 18 unique commits to 4a22180152. Preserve T-7162 tip and chronology checks and current lease handling. A bulk merge would import unrelated differences. |
| T-11121 / T-9214 | aaccf95b6a reached 05f451db62, 48c0a05418 and c6cb92331e under T-11127. The 21 focused checks passed. No conflict markers in the three files. At 16:50:02 an isolated native finish preflight returned an audit, an adversary lens, a scope mismatch and 53 other gaps. The T-11121 base pulls in unrelated edits. Never claim T-11127 as a T-11121 delivery. The original broad test_train proof remains due. |

T-9983 and T-10858 passed a second pair of preflights with independent review details at 16:51 UTC. The original comparison fixtures reproduced a generic private-list error and a raw audit failure. On 9021e782ae 33 selected panel checks and all 69 settings-layer checks passed in isolation. Neither task has native evidence yet. T-7318 has a further tested correction to its sample explanation on the repair branch.

## December 18 UTC · 16:39 hand-merge review on 9021e782ae

* T-8289. The affected selection on the current build still covers 23 paths and 478 tests plus the UI check. Zero skipped paths. Compare the receipt against the module list and confirm the UI command separately. The earlier review request remains unresolved.
* T-13451 and T-13454. The wrapper spans 75 paths. All 132 changed lines appear but only one of seven and four of five files respectively match exactly, with seven and fourteen intervening commits. The wrapper's second parent differs from each inner merge. Neither subject identifies a canonical merge. Neither task has an individual post-merge receipt, reviewed tip or accepted tip. The host criteria cover less work. Mere presence of the lines cannot resolve any of those gaps.
* T-13013. At 16:37 UTC both grep exclusions returned 1 with no stderr and both named test_core checks passed in 6.443 seconds. The effective patterns are lazy or gone. The returned a1b73c6e59 differs from 00d75e5caa. That later change would follow a state pin under an exempt launcher. Preserve the current py.control_reexec behavior for both marker spellings. The exemption test and ControlNoGit passed all seven checks. Retain the conflict and require reconciliation of T-12772 before reconsidering that change.
* T-9983 and T-10858. The exact second parents e0d1c99e0b and c1f15efddd are present at d49f7a8b6a and e3aae04faa. Neither merge has a task receipt. The isolated finish preflights passed at 16:39:10 and 16:39:13 with audit notes. Require native checks first. Only a strong finish waiting for that exact merge can register missing verification. This ordering also applies to T-7318 at 9d41eb6a9a, where the low-sample explanation still needs review.

## December 18 UTC · T-8289 and the held finishes

The named c5ba85a1e5 and returned 9ced46a795 share parent 1234300266 and tree 397ab3fc6c. Relative to the earlier reviewed tree 6ca2a1ef6fba the return changed five files. It handles a lost lane on a reread in serve.py and changes cost and shadow assertions. The task still records a change request on that earlier tree. A return and test pass supply no approval for the subsequent change.

The existing worktree has 851 staged files in the unfinished merge and an unresolved cli.py. An isolated reconstruction matched the staged non-conflict files and differed only in conflict labels in cli.py. Merging onto 17e9d4d586 produces conflicts in all 21 original paths. Preserve the worktree. The independent file-by-file review in private review8289-3563.md maps the eight requested behaviors to current code, including the seven commits in 14e0dc5faf. T-6071's separate remaining roles were folded from T-10885 into T-14172.

The command from T-12700 passed all 18 tests on the repair branch before the malformed-token fix. The eight modules plus further checks passed 24 tests with that correction at 3572. On 9af83dff1e the original and port together select 23 paths, 478 affected tests and an additional UI plugin check, with no path skipped. Require current proof of the full affected set and resolution of the outstanding review before treating either original commit as landed. T-14235 also needs the independent backlog audit. Its direct and indirect dependencies remain distinct.

T-14370 and T-13390 passed isolated finish preflights at 3562. Their broad comparisons are among the cases in [the scope analysis](DIAGNOSIS.md). Neither result verifies the task.

## December 18 UTC · 13:39 state

The 169 unmerged task tips on f8d625f45d comprise 66 missing returns, 45 with changes requested, 10 stale returns, 26 outside the index, one acceptance mismatch, 17 unbound and four returned. A return still requires inspection. The 68 verifying tasks include 22 with pending commits, 22 in build, 12 with no matching merge and ten with green post-merge records. These categories do not imply the acceptance gate is satisfied. Of 882 inbox items six carry criteria. Do not sum inbox and queue counts.

Release 3307 on f8d625f45d reached all 5,709 classes and 37,014 tests, with zero cached, joined or unrun classes. The strict probe started at 12:50:26 UTC. The full suite ran from 12:52:40 to 13:34:34 (2,512.9 s, 18,839.58 CPU s). Run `3ea5a3c5b0fcc689` cleared the previous four failures but reported four new ones. No subsequent diagnostic ran. All 45 records and 19 linked obligations still need proof.

## December 18 UTC · 13:21 review of existing landings

All 131 dry finishes on f8d625f45d returned gaps. There were 25 audit-only reports, 21 asking for an audit and two additional lenses and six asking for an audit and one lens. Of 71 retained-lane candidates 17 matched every initial checkout, tip, review and history check. The other flags overlap. A clean checkout alone cannot settle a task.

Three readers reviewed disjoint groups of 37, 35 and 33 Sampo briefs. Twelve received deeper review. The evidence files are groupA3308.md through groupC3308.md and lensesA3324.md through lensesC3324.md in private scratch. No reviewer wrote a signature or a verdict to live state. The supplemental 3349 suite passed 241 checks on 81c3e0ca8d. It covered directory-prefix refusals, card discovery, returned lanes, admission order, deadlines and local warm-up. Three more read-only finish rehearsals returned no gaps for T-14277, T-14484 and T-11548. These still need release, fresh gates and acceptance. T-14484's split leaves T-14504 separate. T-11548 needs its original pytest commands.

The earlier T-14235 cycle description below is historical. The direct prerequisites were recorded at 07:52 UTC. The merged-backlog audit remains open and was still an effective dependency for 60 open records when counted at 13:18. T-11482 and T-12337 are among them. T-12137 and T-12311 still wait on T-13451, T-13454, T-13460 and T-13477. T-12261 needs T-14677 and T-14678. Porting the eight T-8289 behaviors did not merge the old dirty branch.

Keep T-14389 for its outstanding return history and T-14535 for a representative six-module train measurement. The orphan test is insufficient. T-13428 needs actual spend per delivered lane. T-13443 still needs evidence about approval origin and the broad real-tree cases. The new guard, meter, attribution and commit tests cover narrower issues found by the readers. They do not confer completion on the parent briefs.

## December 18 UTC · 12:39 staging and release reconciliation

The 45 pending-at-start records cover 40 tasks. During the probe one record for T-14459 was running. Counting only the 44 still pending omitted it from the first screen. The corrected distribution is 25 records for 22 verifying tasks, six planned, six active, four blocked and four records on two done tasks. The 19 linked checks are separate. The 22 dry runs found 22 audit requests, 11 missing lenses, five scope findings and 11 other findings. Twelve tasks reported only an audit request. A clean dry result is insufficient for completion.

On the pinned primary checkout, running the staging comparison read-only changed the task scope from eight files to four on T-14578 and seven to one on T-14580. T-14579 stayed at two. T-14581, T-14583 and T-3924 lacked the required single reviewed delivery. T-14580 has an older reflog change based on a different parent, so it stays held despite the corrected scope. T-14459 retains a changes request. Resolve it explicitly. No live state changed in this screen.

The immutable reference scan at 11:57 UTC covered 453 names, 444 distinct tips. Of 423 eligible local histories, 294 were independent and 129 contained by others. Independent trials produced 285 conflicts, six unchanged trees and three changed trees. Contained trials produced 126 conflicts and three unchanged trees. A clean merge alone cannot authorize delivery. The changed trees contain a sealed fixture, a capture-policy conflict or a guard boundary. Of nine unchanged trees, six are distinct rehearsals, one retains uncommitted work and two were reconciled on staging. See [decisions](../DECISIONS.md). Together with T-6829 the projected count is 450 remaining names on this input. Verify against a new inventory after publication.

On 661070316f the before/after source, landed, direct and undo maps compare equal. All 3,499 sources, 2,603 direct markers and 22 undone markers were preserved. T-14580, T-14581 and T-14583 still point to 45b048c553, a223e3efb5 and 6fce01de18. Neither this merge nor an extracted fix earns a task completion.

## December 18 UTC · Candidate at 079890a751

Compared the 453 reference tips in the 11:57:38 snapshot against the new ancestry of the repair branch relative to d56a3662ce. One more exact tip is included, T-6829 at 8db1df13c86d. That leaves 452 names including 169 task references and four returned tips on this input. These are projections until publication. The 283 other names include backup and draft histories. The primary release checkout stays fixed.

| Returned task | Decision |
|---|---|
| T-6829 | Keep existing worker, terminal and seed implementations. 42651e1237 records the ancestry using the reviewed first-parent tree. The two functional fixes are version attribution and malformed history handling. |
| T-6630 | Four changes extracted. The ten uncommitted files at ea4ce57b0b remain intact. No automatic widening of network access or weaker execution tier. No sandboxed whole-suite proof. |
| T-6864 | Five changes ported. Keep the original f2dc28e094 separate. The proposed edit restriction is broader and a proposed probe cannot replace an executed one. |
| T-14555 | 4b9fe1c1de63 is held by the existing sealed-file check and still lacks adversary review. One held return remains visible even when automatic land declines to start. |
| T-7678 | The narrow runner treatment is integrated. The wider proposed scan still conflicts with T-7801. |

The initial 21-task dry run omitted the record already running. The corrected release population and findings are above. This screen supplied no audit, executed no acceptance command and granted no completion.

## December 18 UTC · 11:43 ancestry audit

Two additional task tips, T-14615 and T-8359, bring the total on this candidate to 19 of the original 472 outstanding references. At 27d673c6a5 there were 453 names, 444 distinct tips and 307 independent tips. The other 137 distinct tips are ancestors of independent ones. The independent Git walk matched every review group. Among 170 remaining task references there were 66 missing returns, 45 requests for changes, 26 outside the current index, 17 unbound, 10 stale returns, six other references, five returns and one acceptance mismatch. The returned set was T-14555, T-6630, T-6829, T-6864 and T-7678. Keep the first one's independent adversary review outstanding. No approval or task credit follows from reachability. See [decisions](../DECISIONS.md) for ports and preserved work.

## December 18 UTC · Integration during the release on 01ab8ae368

The 10:46:25 UTC inventory had 472 references, including 189 task tips and 14 returned tips. At 3dc6e3b911 on the repair branch the same input had 455 remaining names pointing at 446 unique tips. Of these, 308 were independent and 138 reachable from another tip. An independent Git ancestry walk agreed with every review group from scripts/sampo_reconcile.py --branch-order. The 17 newly integrated tips are T-10249, T-10419, T-11010, T-11547, T-12622, T-13502, T-13762, T-14399, T-14435, T-14436, T-5083, T-6568, T-6603, T-6619, T-6635, T-6821 and T-7909. Seven of those were returned. See [decisions](../DECISIONS.md) for what was applied versus preserved.

The read-only T-13762 audit used all 14,688 brief paths at 01ab8ae368, with its report directed into temporary project state. It covers the 337 divergent names under foreman/ and worktree-agent-, a subset of all references. It found 122 held by open tasks, 101 possibly superseded on path history, 33 with no missing patch, 31 apparently lost and 50 unknown. Half the unknowns had ambiguous ownership. The other half had incomplete patch comparison or merge-only changes. These are review hints. None warrants a deletion, checkout or close. The first audit took 19.471 s in addition to 1.686 s reading the briefs. The follow-up took 17.627 s plus 1.637 s and matched every original patch list, tip and verdict.

### Specific boundaries

* T-6743 at c881e19da1 stays outside the merge. Ten of eleven historical tests failed initially. The tested replacements in 0740e004e1 cover T-4355 affected files after a fast-forward, T-4421 bound-lane fork on first focus, T-4303 pending priority order, T-6212 an actual two-level stack, T-5690 direct landing attribution, T-4341 and T-6377 moved tips, and T-4578 staged and long checks. Run indexes 5310–5321 include failures and focused green results. Reflog loss can widen affected selection. A reachable commit still needs exact review. A long run can miss a transient modification reverted between the entry and exit checks.
* T-6159 at 415eb2ad7c is contained in 7e48eb0bed. The original 28-commit chain remains outside the repair branch. Five compatible changes are integrated at 6f4c27a1a7. Keep T-13140 open for review against its historic working_blob criterion. No historical control or automatic permission decision was reinstated.
* T-6864's six commits at f2dc28e094 propose a wider shell-edit block and a proposed probe as evidence. Keep the current narrower file-tool rule with actual probe execution. At 11:23 UTC solving.report with recall enabled read 72 verified closes but no matched prior-brief exposures or complete comparisons. Neither a causal effect nor two post-change weeks can be established. Preserve the original tip. Do not use later edits as evidence of what the builder knew initially.

## December 18 UTC · 10:23 branch audit and local-model repair

The 09:49:57 inventory on 168a7ee1d4 counted 491 unmerged local and cached remote references, 482 unique tips. At 81577b325d on the repair branch, 16 exact tips were newly reachable from the first-parent build plus repairs. Nine belonged to original task branches. The other seven were patch-equivalent repairs. None counted as a new task delivery.

Run `python3 -B scripts/sampo_reconcile.py --branch-order --build refs/heads/repair/verified-merge-proof-1217` for the repair branch. Omit the build flag to read foreman/build. The read at 81577b325d took 0.151 seconds including interpreter startup and output parsing. It counted 475 refs, 466 distinct tips and 9,949 outstanding commits. Git's independent merge-base calculation agreed on all 328 outer tips. A separate transitive closure agreed on every relationship for the 138 nested tips. Read common history once. Check each brief, review, returned tip, change and test independently. Historical containment alone establishes none of those. Recompute when the build or refs move.

| Task | Original tip | Disposition at 81577b325d |
|---|---|---|
| T-12388 | 20178a62ee | Keep current theme behavior and unrelated recovery improvements. Broader feature coverage remains open. |
| T-12661 | c8c922738a | Keep locked grant replacement and recover duplicate coverage. |
| T-12076 | 5239f381d2 | Keep owner checks on timeout. Confirm a foreign replacement survives cleanup. |
| T-6349 | 4582d4f549 | Same three test bodies, stronger literal folder handling. |
| T-10604 | 59391e7850 | Preserve verified accounting and the stronger unrelated changes already present. |
| T-8906 | 6a478b93e7 | Restore help and grant tests. No implicit PR filing. |
| T-11016 | 6b87149bc1 | Both named suites passed in isolation. Preserve the new architecture criteria and add the direct census link. |
| T-10532 | b621e41ec2 | Missing return. The original implementation is superseded. Tests keep the default listener off and pin its help to loopback. The lead's old escalation should clear when this tip is reachable on the build. |
| T-12865 | 0ce6f323c0 | Missing return. The old test would mask stronger coverage with a repeated class name. |

A subsequent merge at cdde3073f reconciles T-14493 63755927ce. A watcher-to-child probe on e7544006a7 failed to resolve the automatic local profile. All 152 local-shadow tests and a separate replay of the original 21 Seed and Launch checks passed after the repair. This is an isolated model-selection result. Keep production inference disabled pending the machine admission check.

Merge messages and [the decisions](../DECISIONS.md) give the per-path evidence. Each selected repair merge through 81577b325d preserved tree 5a69bf1c4278b85e14da6265dc74e0b33a449a3d from 4b01aa4d91. Do not manufacture returns or mark earlier implementation steps complete based on this table.

## December 18 UTC · 09:38 close screening

* T-12782 and T-14268 passed both stored checks each and native dry runs in copies of d2b7deb889. T-9589 passed the dry run after both intent and edge review, nine focused checks and five independent Git fixtures. Foreign merges, a longer task ID and a lane owner retain full scope. A correction after a guest's resolution stays visible. The full acceptance command still applies.
* T-14433 failed the private check on d2b7deb889. A fixture without a test runner was read as a request to edit that runner. The rehearsal passed with the two production files at 0a9a817d8. Rerun on the actual landing. T-14389 still needs the worker evidence change and its own checks.
* T-10812 failed four new export controls on the pinned build. The two unplaced writer destinations are pymerge.main and cardauthor._publish_export. A green count against the ceiling alone cannot settle either.
* 5986b7d20 contains 37 commits since d2b7deb889, 18 on its first-parent history. Those are code and documentation commits. No task credits follow from that count. Test logs on the independent tree use `.fm-scratch/green3032.path` through `green3054.path` for the applicable test indices. Detailed decisions and [rollback](../DECISIONS.md) are separate.

## December 18 UTC · 09:21 reconciliation against d2b7deb889

* T-14328 reproduced seven failures on 646a082834. The original seven already passed on 878f1a223. One other case failed out of 355 under a one-slot caller. The two fixture fixes at 9653359e3 and 40bb77fc1 passed the seven plus new and adjacent controls twice. No second full module receipt on the repair tree.
* T-6603 retained the eight requirements independently. T-3032, T-3880, T-4730, T-4759 and T-4903 were already represented. Added coverage for T-4755 and T-4721 and implemented safe retirement for T-3942. The eight selectors passed on their corresponding files, 21 tests and two subtests, plus 30 overlapping nearby tests. Preserve the historical return and its conflicting checkout.
* T-6619 has an [eight-row accounting](../research/T-6619-ci-sweep.md). All 20 failure names from December 2 passed in the targeted checks. The original November reports still lack attributable failure logs. Three complete shard receipts are outstanding.
* T-8906 was present at 1981291e4d and aed8b1232c, including the explicit-scan boundary. T-12413 was at bacffcc53a. On a9ab97b18d the nominated PR selectors passed 13 tests and one overlapping quiet case. The T-12447 budget fix covers the muted and archived combination. The original 6a478b93e7 only changed a docstring over its recorded base.
* Consult [the decision table](../DECISIONS.md) for the branch integrations and rollback. No native task close or historical branch merge follows from an isolated rehearsal.

## December 18 UTC · Rehearsals on 07c9690e4

* **T-8000** reached a clean dry finish after independent probes confirmed the old restart race and oversized PID and the current lock winners. The second parent 63bf998c61 contains a correction after a053bd5698. Inspect the original T-8045 follow-up separately. In a disposable checkout the three checks in the finish ledger passed. Its registration lacked the project's affected command and selected pytest, which was unavailable there. This refusal was valid. With the real Sampo command, 333 test paths were selected.
* **T-8045** was still captured although 16abc255af already implements both parts of the request. On d2987f718f with the two regression tests from that fix, recover.entries raised TypeError and journal leaked OSError. The same two tests passed on the repair and the candidate. Without a start record, an isolated finish produced an unnecessary new capture about adding the test. Issuing native task evidence for the actual step first recorded a late start, credited 16abc255af, exposed 317 linked test paths and retained the need for proof.
* **T-9039** has an original scope finding for plugin/skills/playbooks/references/build/INDEX.md. The first-parent diff on bfa2f4aa87 contains a one-line description of how routing reaches the index. Keep that finding visible. The linked selection names 541 paths. The separate T-9069 feedback identified four absent entries despite a passing seven-book fixture. Check the full installed index and a later failure after a neutral paste.
* **T-13451 and T-13454** still require independent delivery records. Their original AC4 includes test_train.ExcuseSitesKnownRed and EveryPathToTrunkIsReviewed. The host selection omitted them. The two classes passed nine checks in isolation. The T-13477 operator complaint about the fixed PATH was reproduced. Keep the request open where the desired tool is only on the caller's PATH.

The private small2963 and small2977 rehearsals used separate project registrations, three copies of task records and isolated network namespaces. They count as zero production deliveries. No queue transition can be inferred from them.

## December 18 UTC · Tested prerequisite split and launch checks

The conditional proposal below can use the four original tasks as explicit prerequisites for both T-12137 and T-12311. Each already has its own criteria and evidence trail. This avoids a fifth proxy review and makes two inferred waits durable. The 13-record snapshot at 07:31 had no alternate waits on those two tasks. The post-edit check must reproduce the same folds and criteria and still hold both tasks while any prerequisite remains open. Preserve T-13477's change request. The checks in fb4dd4196 cover direct, indirect and folded dependencies during admission. Hand-edited or newly changed criteria still need a graph audit.

T-6864 criterion two now has a recovered implementation in c929d2cf3. The builder must provide two distinct ranked causes with planned probes and execute at least one matching command after the latest of two completed failures. A negative diagnostic can be useful. Empty, stale, interrupted and inconclusive results do not qualify. The hook is limited to four direct file tools, identified fm-builder sessions and the task's own active Sampo lane. Unknown workers, shell diagnostics, recovery agents and the operator stay outside it. The original conflict history and remaining criteria still need review.

## December 18 UTC · Written completion cycle

Run `python3 -B scripts/sampo_fold_audit.py T-14235` from the Sampo checkout with its state present. It reads only Sampo task records. Selecting T-13455 reaches the same host. At 07:06 UTC, the scheduler-only graph was acyclic. Literal task status checks added a cycle among T-12137, T-12311 and T-14235.

1. Keep T-13455's three criteria and T-12700's separate T-8289 landing check on the downstream audit. Preserve all four closures, T-12980, T-12261, T-12137 and T-12311.
2. Collect T-13451 and T-13454 verification and inspect the T-13460 and T-13477 reviews first. Both branch tips are reachable from 81721e011a. T-13460's reviewed and accepted tips differ. The two review fields on T-13477 agree but all four criteria were unchecked. No branch tip was resolved by name for T-13451 or T-13454. Preserve their task evidence separately.
3. When the prerequisite review has its own owner, checks and task ID, redirect only the explicit T-13455 waits on T-12137 and T-12311 to that review. Reread the full graph and restore the original edges on any loss of criteria. The simulation leaves zero cycles in this component. It does not resolve T-12261's T-14677 and T-14678 waits or T-12980's missing citation.

T-10279 requires a separate contract reconciliation. The accepted implementation and tests use the trigger stale where criterion one literally says idle. The dry finish requests an audit and two review lenses and cannot detect that semantic difference.

## December 18 UTC · Native close and reviewed pilot

**Local integration at 722c828315.** The code checkpoint contains 59 commits since 07de87a65c, including 41 on the first-parent path. All 633 combined checks passed in 215.530 seconds on that exact tree. This focused run includes the four repaired pilot branches and regression checks for locks, contracts, cards, train interruptions and settings. The full cold receipt below covers only f9b1c1820b.

**One native close and four code integrations.** At 04:35:53 UTC T-10827 moved to done after both original commands and the affected checks passed. Sampo returned strong verification. That left 87 open manual closes from the earlier 88. The four pilot tasks remain active pending native review and proof. Their code is on the local build. They earn zero additional completion credit. Nothing was pushed or deployed. The first full unattended day and 500 verified deliveries per day remain unproven.

### Four supervised repairs on one base

All four branches started at f9b1c1820b after native planning, explicit file ownership and three criteria per task. Each was reviewed against the actual Git diff. I integrated the exact tips on a repair branch and tested the follow-up changes there. Keep the original reviews and compare the final code again before any native acceptance.

| Task | Source tip | Local merge | Follow-up in application order | Verified behavior |
|---|---|---|---|---|
| T-13679 | 29f87b0d19 | 9a0e912cfc | ecc313dd96 | Both session commands refuse malformed backups. An absent field cannot authorize settings deletion. The deliberate no-original-file case still restores correctly. |
| T-4881 | 3699f44960 | 58909b472f | 9c978fe258 | Two stale contenders cannot both enter. A killed holder releases the lock. A short PID write cannot create a live legacy marker or remove a replacement. All 39 ambient tests passed. |
| T-10858 | 883eb58b3f | 65861f03dc | cbd3cf8fef, 7dc090339a | Written values remain visible through storage faults. New audit lines survive failed truncation. A preset stops on its first audit error and the CLI signals failure. Undo, pins and the page report applied changes. All 200 settings checks passed. |
| T-11758 | 12f088988c | f87e4e386d | 114c917ff | Only an exact binding can skip the missing-scope check. An identical plan can restore the original block. A dropped child can be omitted without losing history. Conflicting signatures still fail. All 147 planning checks passed. |

For rollback create a clean repair branch at the current build. Revert the follow-up commits in reverse order, then use `git revert -m 1 MERGE` with the local merge from the same row. Keep native state, history, backups and source branches. Run the affected modules and the combined selection again before fast-forwarding. For the session changes first reverse 0d40ffccd2 if needed. Reverse b26acd4b41 separately for the read-only slot change. Reverse 722c82831 for the optional launch screen, 7c69232e7 for the card fixture boundary and 6a31db13a for the interruption tests. These are forward changes to Git history. No task transition is rolled back by editing the ledger.

## December 18 UTC · Why already merged work is still open

The private hand2688.json compares all 88 open hand_close briefs on f9b1c1820b with actual first-parent merges. There were 75 active and 13 planned, 78 with a merged stop, five with a conflict and five without a stop. There were 23 tasks whose listed checks were all literal test runner selectors. I used the same open_deps call as the scheduler. The first pass over dependencies alone missed three effective waits. T-8894 waits on T-7619, T-10777 on T-10666 and T-11199 on T-10515. **22 had no effective wait.** Review and receipt checks remain separate.

| Observation | Count | Action |
|---|---:|---|
| Has an open dependency | 66 | Trace folded targets with core.dependency_target before judging readiness |
| Depends on T-14235 | 61 | Separate the two original goals below. For 58 this is the only effective dependency |
| Reviewed and accepted tips do not both match the merge's second parent, or proof is absent | 49 | Review the actual diff from the first parent and subsequent changes |
| Reported return precedes the merged tip | 30 | Prove what changed after the return |
| No unique first-parent match | 3 | Identify the correct receipt without relying on a mention in a subject |
| Passed this limited metadata screen | 6 | Check T-10279, T-10812, T-10827, T-8000, T-9039 and T-9589 against their original contracts |

Rows overlap. This screen distinguishes a missing returned tip on an old hand close from a return with unrelated history. It is not native close authority. All 36 parseable partial dry responses requested an audit. A sample of dry output cannot establish the other 52 outcomes.

### Reconstruct the release order

1. T-13455 was dropped into T-14235. The old acceptance requires T-12980, T-12261, T-12311 and T-12137 closed. The last two explicitly wait on T-13455 and now resolve back to T-14235. This is a circular acceptance condition that a graph of explicit dependency IDs alone misses. It explains a scheduling hold. A manual finish can have other blockers.
2. Preserve the prerequisites on T-13460 and T-13477. Both are ancestors through c7ef3e4c29 and ecb020a77c. The former includes the returned changes f935b5f7c787 and 16d62c8c2d4f via 8262819c5e and 8420222535, for T-13451 and T-13454. The configured _integration_wait in lanes.py requires each task's own first-parent merge and green record. A nested branch merge is insufficient. Reconcile original ownership and individual review against each batch diff before permitting a new receipt. No synthetic merge or duplicate patch is justified.
3. T-14235 also includes T-12700, a different request to land T-8289. The named c5ba85a1e5 and current 9ced46a795 have the same parent 1234300266 and tree 397ab3fc6c. Neither is an ancestor of this checkpoint. Preserve the dirty worktree. Resolve the requested changes, check each of the eight original members and review the actual return. Give this independent work its own contract.
4. Once the underlying conditions have real evidence, use distinct records for the prerequisites and the outcome audit. A successor that checks whether T-12311 and T-12137 finished cannot also be their prerequisite. Preserve original waits and history until the split has been validated. Recompute effective waits before any dispatch.

### Independent readings

Claude reviewed five first-parent diffs. T-6483 and T-10666 have supporting implementation evidence and still need native proof. T-8617 requires additional execution and review of its retry counter. T-11328 needs a land test with a missing lesson over site files. T-12151 calls for next-tick recovery. A task close or block can wake blocked.due early. A landing without a close is absent from blocked.WAKE. night._review_tasks calls blocked.review, with no guarantee on the next pilot tick. Reproduce with a landed but open blocker, then test a changed block, a held lane and a revisit date. Never call the entire model-assisted nightly sweep every tick.

## December 18 UTC · Manual diagnostics and controlled failures

* T-13451 and T-13454 passed all 210 tests in the 14 named groups. The two-worker run took 396.0 seconds. T-11386 passed all 28 lease tests, and T-11985 passed the five PastReview tests. These do not establish the individual receipts or settle T-14235.
* T-10812 passed 17 inventory tests and its maximum-count check. T-10279 passed 285 tests in a combined selection. T-9589 passed the 20 selected conflict cases. T-9039 passed nine tests and seven subtests under the available pytest interpreter. Its recorded .venv/bin/python is missing. T-6483 passed 24 sync group tests and T-10666 passed 14 specification tests. These observations overlap the full gate. None was counted as a close.
* A Git archive cannot satisfy tests that inspect the working repository. T-8000 skipped one of 141 checks in that environment. The repeated selection passed all 141 in 34.543 seconds in a real Git checkout. T-10827's 53 shape tests passed, but its other command failed in the archive because card suggestions require a repository. Running in a real worktree with TMPDIR inside another checkout then exposed a different error. Two plain-directory card tests discovered their parent repository. The native attempt failed and recorded only the second criterion as successful.
* Moving the temporary directory outside Git made both affected tests and the portability wrapper pass. In 7c69232e7 I bounded Git discovery for those two test fixtures and cleaned up their temporary directory. The original assertions remain. The nested and ordinary runs passed 26 and 34 tests respectively. Revert 7c69232e7 to remove this test isolation fix. Evidence is in trial2687, trial2694, trial2695, real10827 and green2697, green2699 and green2700 in the private integration scratch directory.

## December 18 UTC · Recovery of three distinct implementations

The latest [inbox review](INBOX_REVIEW.md) maps four parent briefs and both smaller requests with runnable criteria. Keep the following distinctions in the inventory.

| Task | Evidence | Disposition |
|---|---|---|
| T-10543 | The work in the retained checkout based on 5d14a623b8 had no corresponding accepted commit. The original 17 tests passed when ported. New tests exposed 19 failures including subtests and a later self-citation failure. | Reviewed port d5bea1e27f on current integration base 74b4ce8592. Preserve the earlier checkout, review request and task history. |
| T-10532 | b621e41ec2 was an old unreturned implementation. Expanded tests reported 16 failures and four errors. | Reviewed replacement 9f578d3699 on 74b4ce8592 with 37 passing tests. Preserve the original lane and its verification debt. |
| T-13140 | The older embedded-code feature is on foreman/T-6159 at 415eb2ad7c. It was 20 commits ahead and 8,651 behind 74b4ce8592. The current smaller implementation from 002295d829 has a different opt-in contract and no working_blob. | Keep the tested patch on the original base. Review the full T-6159 behavior before choosing a compatible port. Do not merge the unrelated history or mark either task complete. |

The T-13140 multibyte fixtures measured 24,124 bytes against 24,000 and 1,045 against 920. In a private clone, 9b5c092150 reserves the actual UTF-8 length of the marker, omits it if it cannot fit, and corrects the description of symlinks in working_blob. The original selection passed 38 tests on that branch, including the gate. The separate gate selection also passed. A sweep of 756 cases exercised 510 truncations, 246 omissions and 232 multi-file cases. The clone lives at `.fm-scratch/cut2635` under sampo-flow. Its single patch `T-13140-on-415eb2ad7c.patch` in the scratch root has SHA-256 `41130e8986377f2f20ea6ddd077eaa869e1cf55c0eda990c2fdbf9351db38899`. It is outside the primary repository's ref count. Drop the proposed patch to undo this isolated work. Originals are intact.

## December 18 UTC · Reconciliation at fec85cdc27

All three isolated repair tips are now ancestors of the local build. Each had the same starting revision 9eefbcbfb6. Their original commits survived and the integrations are d1457631c2, ba4b7eff21 and 5908226b74. The 201 previously unmerged task branches still have independent requirements. No earlier task return was promoted on the strength of a similar title.

The native planner moved six inbox entries into plans. T-14673 owns event reporting, T-14677–79 cover wiring and T-14680–81 cover remote installation, privacy and accounting. Comparing dependencies before collapsing batches left 42 tasks in or behind cycles. The actual 2,638 scheduling units, including 227 batches, have zero reported batch cycles. Eighteen distinct dependencies outside the live brief index all appeared in the archive. An archived ID still needs its recorded state and any replacement checked.

At 00:15:38 UTC the open count was 3,687, including 1,651 captured, 1,600 planned, 232 active, 138 blocked and 66 verifying. A further 26 were deferred. There were 894 visible inbox entries. All 491 unmerged refs, 928 registered checkouts, 43 pending merge records and 12 linked obligations are separate inventory objects. The private TSV also retains 3,713 task rows. Do not add those counts as distinct tasks.

## December 17 UTC · Proof review on 9eefbcbfb6

There were still 201 unmerged task tips and 21 recorded returns at 23:46 UTC. None gained approval from the cold suite alone. The older T-6817 tip 3089649fc9 had 18 unique commits and trailed d58de84c50 by 7,731. Selected changes passed 12 of 12 original criteria on 71702a7863 and again on f91c451dde (72 and 74 executions including overlaps). Keep the original return separate. The private ac2548.path manifest has SHA-256 d6a9bcf34209f3168d5ac715c9ec095fbf3eff3ce227b0fbd5fd391b07380064.

| Brief | Evidence and action |
|---|---|
| T-14672 | Five of six initial retention cases failed. Nine new cases, 121 integration checks, the strong control and the full suite proved preservation. Keep deliberate drops separate. |
| T-14660 and T-14661 | The original controls on f648fa5a8a and 99a9bf1c8e failed as expected. Reversals proved 4/5 and 0/1 before 35 and 16 unrun checks. Isolate watch.py's shared _metric edits. bf49589b2c detects a missing partial read. 9d9f99998d detects wrong order. 0f223c8ae4 and merge 7ea39f3b39 still mix changes. |
| T-14667 | Archived-key control failed on 5881976ed6. A quoted case passed even before repair. Of 24 positive checks, reversal proved four of five attempted with 39 unrun. The _prod_idle hunk survived. The credited 85b94da3d7 excludes concerns.py. Separate that change and reproduce the recursive lock in a fixture. |
| T-14668 | All 37 positive checks passed. One of two reversals proved sensitivity with 66 unrun. Restoring unused REPEAT_FIX_CAP survived. Correction after inspecting reverse2571/14668-reversed lines 4–40. Reversing fbc1f0da8a returned R4 where R7 was expected and rescanned the archive across the seven-day cutoff. Both are R7 witnesses. The separate native mutation shortfall remains open. |
| T-14444 | Two hunks remain after exact side-merge attribution. The guard reversal failed as expected. The docstring survived. Preserve the unresolved requirement. |
| T-6864 and T-14555 | Recover the absent checkout and the edit-refusal proof for the former. The prompt alone did not exercise that path in 69 measured exposures. Retain the latter's protected fixture hold. |

See the private contracts2558 and reverse2571.path results. Synthetic controls and overlapping tests do not count as deliveries.

## December 17 UTC · Why the sweep selected zero lanes

At 20:48 UTC I mounted the Sampo build at 2ad6feb877, its lane directory and the foreman-4a056f state read-only, with the d50d330b65 plugin mounted above it. Network, workers, models, shared Git writes and unrelated project state were unavailable. `timeout 90 sampo lane pilot --all --dry --json` took 16.676 s and returned zero rows. This is an idle sweep. A populated sweep still needs an actual trial. The separate synthetic 21-lane timing is in [the report](../REPORT.md).

At 20:50 I followed the same preview path in `lanepilot._awaiting`, `lanes.awaiting_merge`, `core.finished_lanes` and `lanepilot._review_wait`. I checked the recorded return against the branch for all 21 and used `git --no-optional-locks` to inspect their Sampo checkouts. All 20 present checkouts had the expected HEAD. Four of the 11,061 briefs passed the first wait filter. Only two belonged to this set of 21. Both still had review stops. Here is one reason per return. Several also have dirty files or independent review requirements.

| Count | First observed reason for holding work | Affected tasks and recovery |
|---:|---|---|
| 9 | Conflict recorded on the same tip | T-5083, T-6349, T-6603, T-6829, T-8906, T-10604, T-11016, T-12076, T-14435. Reapply only outstanding requirements on a new base. Preserve the old checkout. |
| 4 | Recorded base equals returned tip | T-6619, T-7678, T-8359, T-9846. All have run_kept. No commit survives exclusion of that base. Preserve the original evidence and recover the correct owned range before reviewing. T-8359 contains work naming another task. |
| 3 | Dirty checkout | T-6630 has ten status lines, T-14436 two, T-14615 three. Inspect both staged and unstaged changes separately from the recorded tip. |
| 2 | Other recorded stops at this tip | T-11010 has a core guard stop. T-14399 has a refusal. Resolve the underlying finding before reconsidering. |
| 2 | Review refused to repeat | T-12388 reached the exception limit. T-14555 still trips its gate. Keep both stops until the input or evidence changes. |
| 1 | No recorded checkout | T-6864 has an exact branch return and no lane path. Recover its ownership before reconstructing a checkout. |

The private captures are in the sibling sampo-flow checkout under .fm-scratch/real2473.path, why2474.path and why2475.path. The scripts' return_markers field reports recorded evidence. It deliberately leaves live checkout and wait decisions to the real planner. Markers can overlap. An absent marker says nothing about readiness.

### Review of two overlapping batches

Two assistants independently examined the original tasks on 2ad6feb877. The local evidence is in .fm-scratch/audit2463. Run `sha256sum -c SHA256SUMS` there. T-14435 contains eight parents and 81 folded originals, with 18 retained checks. The initial classification was 17 plausible matches, 11 partial, 15 gaps and 38 requiring review. Sixteen overlapped other work. Of five missing test names two have since been restored for T-9653. A passing host check cannot establish all 81 requirements.

T-14436 includes 11 originals. The audit mapped 35 selectors and seven historic command records. Four historical failures remain unattributed. T-11266 refers to an older hot-path test on 3389d63981. The current replacement exercises different code. For T-6215, 49 taskless tripwire reports cannot settle by closing a task. T-6448 now has positive acceptance evidence, covered in the report. Both original batch checkouts retain edits. Neither batch is credited as delivered.

At 20:53, `python3 -B scripts/sampo_lanes.py --returned` on the candidate scripts at 24e3a7f074 against 2ad6feb877 reported 201 unmerged task branches. Nineteen of the 21 returned tips need rework and two require review. Eighteen have at least one return marker. The full list is in .fm-scratch/real2477.path. The nine historical conflicts above are stops in the pilot's input, while this later comparison considers conflicts against the current build.

### Original checkout boundaries

At 20:57 I recovered the start commits of all four kept lanes. The oldest local branch creation in the reflog agreed with the sole merge base with 2ad6feb877 in every case. The full excluded history matched exactly under both comparisons. All four have dirty worktrees. Restoring a field alone could include another task's work. The private snapshot .fm-scratch/originals2482.json records exact SHAs, trees, history and changed paths. SHA-256 is 5c2e54aa9a34ff39f17f81c9db2b1d13906a7de7af38f42c2a3619c970c62ae9.

| Task | Original commit | Returned tip | Unique commits | Changed paths in commits | Status lines in checkout |
|---|---|---|---:|---:|---:|
| T-6619 | 3844b4de3d34 | de42adff8627 | 1 | 5 | 2 |
| T-7678 | 9a17b4a3f2bb | dd98f5f01732 | 16 | 4 | 11,494 |
| T-8359 | cf3fd0a18052 | e83bb6b44ce6 | 11 | 8 | 2 |
| T-9846 | 8fb641ab9034 | 441ec8ef0ae6 | 1 | 4 | 2 |

### T-14437 · Which merge broke verification

The original request names 52946de740. This has a single parent 43099e2f2e. The integrating merge is a552cdf922, with first parent b5e36218f6. Its ledger record for T-11542 was covered by a874365fb3. Two later records for T-5682 and T-5683 were manually reset. They cannot establish correct automatic attribution. I replayed the two failing test_lanes.Lanes cases named in the T-5682 record on isolated Git exports. See the same task scope test and the finish after two other merges test in .fm-scratch/history2479.path and history2481.path.

| Revision | Successful tests of two | First failure |
|---|---:|---|
| 43099e2f2e | 2 | None |
| 52946de740 | 0 | Strict shape check refused a project without a runner. |
| b5e36218f6 | 1 | The finish fixture lacked a command for hunk proof. |
| a552cdf922 | 0 | Both failed at the strict check. |
| a552cdf922 with only 52946de740's lanes.py diff reversed | 1 | The independent hunk failure returned. |
| 282b07209b | 1 | The check correctly handles a missing runner. The hunk failure remains. |
| 3fdad5e6aa and 24e3a7f074 | 2 each | None |

T-14433 already repaired both paths. The distinction between a project that never had a runner and one that deletes it must survive. Fifteen targeted tests at 24e3a7f074 passed, including TrunkRedBisect, PlantedRedSettles and both historical cases. The first three named checks for T-14437 are present. The fourth selector, test_planted_culprit_is_reverted_and_tasked, is absent. Identifying a culprit and naming its task in a fix do not prove automatic reversion and assignment to the original author. Leave this criterion open.

## December 17 UTC · Rechecked all unmerged local branches on 89eb33cb3c

At 20:10:28 UTC, 489 local names outside the integration history represented 481 distinct tips. The snapshot includes the working recovery branch at 294c8f0348. It will change as this work lands. No remote fetch or destructive operation is needed to reproduce the census.

| Unit | Conflicted | Identical result | Changed cleanly | Total |
|---|---:|---:|---:|---:|
| Distinct tips | 444 | 13 | 24 | 481 |
| Names | 452 | 13 | 24 | 489 |
| Task names only | 193 | 0 | 8 | 201 |

All 481 had a merge base. Of these, 428 had exactly one. Skip any attribution that assumes a unique ancestor on the other 53. A clean merge remains subject to review, current ownership and verification. None of the eight can be taken over as an unclaimed task.

* T-10532 and T-14388 have no recorded return. T-11869 is blocked and also has no return.
* T-11995 and T-13147 have returns for other revisions. T-12931 and T-6590 also have change requests.
* T-14555 is the sole exact return in the clean group. The protected fixture and failed literal check described below still apply.

The remaining 16 clean changes are ten drafts, four repair branches and two scratch branches. The 13 identical results are twelve repairs and one scratch branch. Keep their original names, receipts and history. Do not auto-close any. The earlier 11 clean task applications on 5c243555fc fell to eight. Reapply each comparison after trunk moves.

The private evidence is in the sibling sampo-flow worktree under .fm-scratch/localrefs2440. SHA-256 for refs.json is 23efc3f381f9ce8b9fbcad908e0e72a9eea78bd036f59bfd597847dfc055d5eb. For audit.jsonl it is acb4ee59290f4713f85d34c68f7eb936866cf2cb9fd23e226c55df1d02aff9c2. Compare names and object IDs using `git for-each-ref --no-merged 89eb33cb3c --format='%(refname) %(objectname)' refs/heads/`. Run merge trials only inside a disposable repository with its own Git common directory. See [the decision log](../DECISIONS.md) for the driver side effect.

## December 17 UTC · Follow-up on four historical branches

The earlier 201-tip trial used 5c243555fc. The checks here used c6d1f0d754 and a private export verified against tree 7111a54aaadd69a01b82d2d391f970f7bc92c7df. Every original tip remains distinct from replacement work.

| Task | What remains on this tree | Decision |
|---|---|---|
| T-11995 | All nine selectors passed 132 tests. The names paragraph matches. a814a42d5a, fc2e37d1fe, 14d76c7c83, 2c9f96356a and 3c506d7f24 cover later changes. A direct historical merge duplicates the command exemption for expanding a spec. | Keep current behavior. Preserve the stale return for reassessment and check the outdated guard explanation separately. |
| T-12865 | Three DoneTaskNoLane tests passed. 5fb2a3a941 covers old dispatch and stale-head changes. A fresh comparison conflicted with the old test under both file merge methods. | Retain the new test. The earlier clean application is stale. Check current dispatch and existing return ownership before closure. |
| T-14555 | All 38 guard case tests passed including the offline judgments from 2c1fb563e9. The separate literal check failed. 4b9fe1c1de changes both protected files named in selfgate.py. | Preserve the hold and the failed criterion. Do not relax the corpus or infer permission from behavioral similarity. |
| T-12661 | 20066a0cb4 and da7448ce35 already address old permissions and tampered settings. 1d119f9e80 contains setup failures. A replacement target still inherited three failures, or a late success could erase three new failures. | Keep the original task closed. 6c2ae50a91 fixes both newly reproduced effects under the existing lock. The focused tests use mocked delivery. |

The first three checks produced 173 successful tests and one failed literal check. The two notification regressions failed before the change. All 13 focused checks and the wider 72-test integration selection then passed. No real send was made. Private reports are in /tmp/smp-audit-krX8lSOCvR and the sibling checkout's .fm-scratch/green2418.path. These checks do not grant review or change the sealed fixtures.

## December 17 UTC · All task branches and inbox leads on 5c243555fc

The local integration checkout contains two private companion files to docs/RECOVERY_INVENTORY.tsv under `.fm-scratch/review-5c243555fc/`. The saved build is 5c243555fc5324b7e5d97ef0a8ebeab10c4f7e7c. Do not reuse these results as current review after a change.

| File | Reconciliation | SHA-256 |
|---|---|---|
| BRANCHES.tsv | 201 distinct IDs, complete ref and tip equality with the task ref snapshot. Disposition and next action on every row. | e4d2d49bc9d4f0a141b3d471f45d75579dd65c4d72e94d11c40659fb24807c2a |
| INBOX.tsv | 924 distinct IDs, equal to the snapshot's visible inbox. Keeps both snapshot and observed state. | ba675c556eade9ef35fed39092ab3b0a1cf602e000b3ceee2746c1a50fa7de9d |

The integration experiment used `git merge-tree --write-tree <build> <tip>` with a private object directory and the repository's merge drivers. All 201 tips were rechecked. Conflicts occurred on 190 (94.5%). The most common overlapping paths included cli.py (58), lanes.py (49), hooks.py (40), train.py (35), core.py (31) and plugin/tests/run.py (27). A conflict can involve several paths.

| Clean application group | IDs | Next decision |
|---|---|---|
| Return missing | T-10532, T-11869, T-12865, T-14388, T-8473 | Check ingress, audit, ownership and tree identity. Keep the dispatch and FIFO ports separate from historical acceptance. |
| Return stale | T-11995, T-13147 | Compare the newer head and request a return for exactly that tree. |
| Changes requested | T-12931, T-6590 | Resolve each recorded request and obtain fresh review. |
| Outside index | T-12661 | The old task is closed. Recover missing notification protections on current code and test locally. |
| Current return | T-14555 | Keep the sealed fixture hold and review both criteria independently. |

A single history pass from October 1 examined 20,298 reachable commits. Of 924 captured IDs, 137 had a code candidate, 26 had test-only matches, 7 had other mentions and 754 had no subject match. Independent source and test tags named 204 IDs. These sets overlap. Of 924 briefs, 907 lacked criteria and 13 had executable checks. The 517 inferred selectors need inspection before use. Never run a historical command based on a textual match alone.

The missing-return review found 31 possible leads in 73 refs. The requested-change review found 40 changed trees and 11 unchanged. For the remaining 56 outside the current returns, 17 tasks were closed, 11 dropped and 28 open. Fourteen of the 17 unbound tips had a newer checkout head. These outcomes describe their respective groups. No historical tip was promoted by this exercise.

## December 17 UTC · Current returns inspected at 18:34

On f4b18e0e8d, all 21 tips labelled returned still matched the return field. For each, compare files changed on both sides of its merge base and subtract identical final content. Twenty tips had at least one such divergent path. Nine had a recorded conflict stop, one a guard stop and one a refusal. A shared path can merge cleanly. A historical stop may no longer reproduce.

| Return and tip | Divergent paths / changed | Disposition |
|---|---:|---|
| T-10604 · 59391e7850 | 7 / 7 | Reconcile cost.py and targets.py with the current ledger. Isolate the earlier conflict and require the original cost check. |
| T-11010 · 893e514731 | 3 / 4 | One identical path. Resolve the recorded guard finding before proposing the divergent documentation and tests. |
| T-11016 · 6b87149bc1 | 4 / 6 | Compare the routing manifest and current sources. Reproduce the recorded conflict in a disposable checkout. Both original checks remain due. |
| T-14555 · 4b9fe1c1de | 0 / 2 | Check the original criteria against the sealed fixtures and previously integrated behavior. Absence of overlap alone cannot authorize this merge. |

Repeat using `git merge-base <tip> <build>`, then `git diff --no-renames --name-only <base> <tip>` and the corresponding build comparison. Check whether each file is identical at the two endpoints. A changed tip loses previous review evidence. Do not modify any original checkout during triage.

## December 17 UTC · Selected ports and queue receipts at f4b18e0e8d

The 18:16 snapshot has 201 unmerged foreman task refs. The census assigned each exactly one initial reason. It found 73 missing returns, 51 requests for changes, 28 outside the open index, 21 current returns without an aligned acceptance, 17 unbound records, ten stale returns and one acceptance mismatch. Classify new commits again. An old merge or reviewed ancestor cannot authorize the next tip.

| Historical source | Retained change | Still separate |
|---|---|---|
| T-6736, T-4304, T-8330 and T-6714 | Replacement wiring, sparse comparison index, recent spend scan and seven-day rework report | Full original requirements and review remain due. No new automatic drift filing. |
| T-12815 / T-11647 and T-8054 / T-7958 | Transient refusal expiry and re-review wakeups during a running pilot sweep | Historical carriers also contain unrelated changes. T-12815's unknown-owner relaxation was excluded. |
| T-13519 / T-11425 and T-6719 / T-6083 | Preserve the retry slot for work that can proceed. Check owned writers before handoff. | No authority to reclaim a detached session or unknown checkout. |
| T-6817 / T-5655 and T-11385 | Isolated holdouts, per-model comparisons, real output assertions and worker replay detection | Existing training data is untouched. No protection claimed against a worker intentionally fabricating a receipt. |
| T-14412, T-12330 and T-13854 | Reproduced one failure, four failures or errors, and one error respectively. Reran the existing test-only repairs on their original revisions and current integration. | T-12330 still needs the linked test suite. The current T-14412 helper differs from the name in the original report. |
| T-14409 and T-14424 | The regression at the parent and all current ledger index tests were checked. Only T-14409 was submitted to the full run. | Check its linked result before proposing done-in credit for the twin. Never count a duplicate as another delivery. |

For T-13727 and T-14626 the current caller under mods/sampo-ui/hooks/register.tsx selects the graphical path on supported terminals and a board fallback elsewhere. The two machine-derived dead-code reports were retired with that evidence. Source and 37 image tests were retained.

## December 17 UTC · Current recovery from held branches

The original 201 task tips remain in place. Treat an integrated change and an approved historical branch as separate evidence. In ad579fb3e8 the recovered changes cover T-6841, T-6497, T-6079 and T-6357. In 48b86dc4b5 the covered cases include T-13519, T-11040, T-9927, T-13510, T-7610, T-10005 and T-11819. The integration passed 138 and 140 checks respectively. Do not transfer acceptance across a changed tip. Earlier deadline proposals on T-13512 and T-11981 could report success too soon and remain excluded. The test digest in T-10332 still needs its 10,000-run comparison. T-8561 has later holds. T-6161 needs an independent permission review.

For T-14576 and T-14598, the accepted changes are 5d8e1d8660 and d45ade4246. They protect a stale lane from being mistaken for its parent, preserve altered checkouts, report one unreadable head once per sweep, and read failure counts from the same command that ran. T-14639 was already covered by the production wait flag. ae6dd887b1 now checks cutoff, backlog and capacity through the real CLI in a fixture. No live lane was removed.

The ledger test reports T-14409 and T-14424 refer to an old failure caused by sharing the memo between the expected and actual reads. 777a88b372 provides the independent scan. Twelve ledger tests plus the native fixed hook replay for T-14623 and T-14650 passed in 7.54 s. The full replay request still has its separate pending verification. The UI module for T-14659 matched the previously tested tree 3dd6ebeaf3ce, which had 282 recorded plugin passes. These checks alone do not close those briefs.

## December 17 UTC · Returned work and requested changes

The 201 task refs still include 21 returned tips without matching acceptance. Eighteen of those 21 had conflicting recorded checkouts. T-6630 and T-8359 yielded six tested fixes, including rejection of a substituted final symlink in an isolated Landlock child. T-5083, T-6349, T-6603, T-6619, T-6829, T-7678, T-8906, T-9846, T-10604, T-11010, T-11016, T-12076, T-14399, T-14435, T-14436 and T-14615 include replacements, partial recovery or incompatible policy decisions. T-12388 would undo later sync work. T-14555 has protected fixtures and a separate replacement in df8df22f0d. T-6864 lacked a recorded checkout and has a recovery in ccb90b2d52.

Of 51 requested changes, 11 tips matched the tree prefix in the request and 40 differed. Seventeen returns matched the current tip, eight were stale and 26 were missing. Only selected changes received detailed source review. T-10422 and T-8307 yielded four fixes. T-12451 and T-8620 have current replacements. T-12600 needs independent review. Its own stamp was excluded. All review records and original branch tips remain intact.

T-3606's original native comparison on 19dbdcd696 selected 19 changes. On 090fbd5247 an isolated replay of the revised ownership logic selected six and detected each reversal. T-13699 and T-13713 still include 378 and 379 changes to train.py. Neither original edit reversed exactly on that revision. T-12807 spans two code commits. Keep their separate controls and the larger proof requirements.

## December 17 UTC · Active review and spent requests

The read-only comparison covered 335 open briefs with a branch and relevant review or change fields. Five changed tips can seek a new review. Three unchanged capped requests stay held. Among 62 branches with a matching notice, 25 had later commits without a dead request, including 15 with no changes requested. T-12931, T-10732 and T-12105 illustrate why a printed notice cannot end the wait.

T-3606 remains open. At 19dbdcd696 the native check selected 19 changes. The first concerned batch bisection. The original cfb02027ed code patch can be reversed in an isolated index to 5c95ee908d5e and reapplied exactly. A control passed 13 tests. All six individual reversals broke those tests. The related proof on the wider checkout remains required. Later disk changes also touch the same function. Preserve this distinction.

## December 17 UTC · Historical branches at a874365fb3

The 201 task branches split into 73 missing returns, 51 changes requested, 21 returned, ten stale returns, 28 outside the index, one acceptance mismatch and 17 unbound. All 73 missing-return branches conflicted in isolated comparison. There were 1,190 conflicts across 435 paths. The three most common files were cli.py (28 branches), lanes.py (20) and plugin/tests/run.py (18). None had current review or acceptance. T-11547 carries explicit revert evidence.

Recorded causes partition the 73 into 18 builder stops, 12 active, eight pilot escalations, eight resume escalations, six other stops, five outdated reviews, four absent lanes and three each blocked, lacking retention, pilot exceptions or start refusals. These are triage labels. Each branch still needs an individual content comparison. A separate stale scan covered 848 bindings with one missing ref, 844 rework recommendations, two modernization candidates and one possible close. It took 32.36 seconds. Do not add these overlapping inventories.

T-11366 passed a native baseline failure and repaired check. T-12516 met both criteria. T-11457 and T-11556 passed checks for the earlier reconciliations after reviewing both sides and documenting their scope. T-8908 brings 22 historical commits and launch hardening together. The recovered T-14306 implementation passed all three selected regressions. Its affected-files check remains open.

## December 17 UTC · Triage before another dispatch

The snapshot at 15:01 UTC contained 27 small, laneless tasks with every step marked complete and a verification command, after excluding dependencies and batch or lead assignments. Twelve had a matching pending merge check. Fourteen lacked a recognized strict merge. T-11366 had a merge and needed a valid regression witness. A completed checklist grants no authority to close these tasks.

* The standalone pilot case in 8d73bfbe62 fails on b5d3e5e72a and the parent of 32126128b8 at the expected assertion. It passes on the original repair and integration. It also checks wrong-task, wrong-tip, self-approval and later-finding cases.
* T-10666 passed 21 spec expansion and parsing tests with simulated responses. The old change comprised eight hunks. The current broad view selects 731, including later command and credential checks. Preserve those changes.
* T-13709 and T-13710 reached strong native closes. The mutation checks caught 7/7 and 2/2 reversals. Their linked work remains unresolved in the delivery count. T-13699, T-13713, T-12807 and T-5151 still need independent attribution.

## December 17 UTC · Requests reviewed against integration 34aa66eb9b

T-13700 and T-13712 are done with strong evidence. Each recorded five runs, no typed proof and both review lenses. T-13700 adds a persistence test. It fails at the missing API on d52f51d70a and passes with the API on f935b5f7c7. It makes no claim about which product change implemented the API. T-13712's draft fixture failed on 4e206c857d and passed on f6b8ade56a. The close calls took 54.7 and 144.2 seconds. Both called out missing actionlint on PATH. I checked the existing private binary against its recorded SHA-256 and separately ran v1.7.9 on .github/workflows/test.yml successfully. The user PATH was unchanged.

T-12809 also reached a strong close. Its three same-backend planner and builder tests ran on 34aa66eb9b and checked changed prompts, refusal context after reload and the stop before a fourth paid call. The clients were simulated. T-12807's two focus tests failed on 371b0a66b8, passed at 1d57aceeeb and passed again on integration along with a separate worker feedback test. The historical scope still selects 907 changes, so that request stays open. T-13709, T-13710, T-13699 and T-13713 also hold original failure and current passing evidence. They await independent closure checks.

The old lane plugin printed done and logged task_done for T-13773 at 13:47:49 UTC. Its actual status is verifying. The requested comparison passed, with no change to merge. There is no matching merge on foreman/build. The delivery counter consults the current brief, so T-13773 is excluded.

* T-13699 and T-13713 pass their requested tests. The replacements e6037de100 and 84f611881b prevent exact reversal of the old patches. Reconstruct both successor changes with tests before narrowing the historical attribution. Each currently selects 343 changes in train.py. T-12807 spans 518 cli.py and 389 serve.py changes. T-5151 remains ambiguous.

## December 17 UTC · Five reviewed repair branches and their original returns

| Original | Result on the integration branch | Outstanding work |
|---|---|---|
| T-14359 | The four older changes have later equivalents in ac6b10cb364f (the original 2a0013ba89 is outside build), f577db83c1, cd71aa3cb1 and cb484bb21a. T-12817, T-11354 and T-11404 have 34eb9f4abf, 339c0f8760 and bbaec0b68a. The prior attribution of 46e44ff977 to T-12305 is unproven. It names T-12270. The original gate passed 53 checks. c8dec280fc adds CPU-spin protection for T-14378. | Keep T-6355 dropped. An association with one promise does not establish that the task proves it. Preserve the old conflicted checkout. |
| T-14367 | Decision handling, worker preservation, nested locks, lane-root hints and final Stop processing are present in d7f991790e, 1e6c95c0e2, 87397c7539, 5d9c69386b, 64fb4e860a and 7b52d19ebc. The seven acceptance classes passed 53 checks. b2163f3171 brings in the new wait fixes. | No original full command for T-10971. The T-12073 timeout history and hour of re-execution lack conclusive attribution. No approval exemption. |
| T-6778 and T-5183 | The original scope largely existed. 2fba61241a fixes tied vector order and e3fa9cab56 includes smaller card responses and accurate Python caller locations. | Earlier rejection involved a separate guard edit. Preserve the changes-requested status. Leave T-10667 dropped. |
| T-13901 | 430c011f0f brings in comparison eligibility, an optional local author, scorecard validity and cohort checks. T-5538 and T-7533 already have 5f081f4657 and 5049ba9520. | The host and six requests lack numbered criteria. Live grades, capability rounds and backend availability still need proof. |
| T-3882, T-5453, T-5460 and T-3874 | 3b80769602 contains release update checks, local session handoff and reload guidance. | Tested as fixtures. No live update, remote control, automatic typing or restart. |

The 201 task refs remained unmerged. Of them 73 lacked a return, 51 had requested changes, 28 were outside the index, 21 were returned, 17 unbound, ten had stale returns and one mismatched acceptance. Original branch acceptance still needs the correct tip after review. Integrating superseding code does not make conflicting older checkout contents safe to publish.

## December 17 UTC · Current returns examined against 63257a5293 and its successors

**Why six starts can be worse than five.** Of 21 returns without matching acceptance, 18 had textual conflicts. Nine of the 18 also had a conflict stop on the brief. A read-only replay offered all 18 tips in task ID order at once, using the local six-worker cap. Reading their incoming changes took 108 ms in one observation. The first six included four repeated path occurrences. Reserving paths selected T-10604, T-11010, T-12076, T-14436 and T-14615 in the first group with none repeated. A match here means a shared changed filename, including clean changes and the two sides of renames. The review rounds below group only textual conflicts. The two routes answer different questions. No agent was dispatched by this replay.

| Return | Evidence and disposition |
|---|---|
| T-12076, 5239f381d2 | fa378d67ba already retains timeout recovery. Keep the regression coverage the old tip would remove. Exercise test_lanes and test_lane_stale_lock. |
| T-14615, c5c641e574 | af969ccde8 and 208bd6bfd0 already apply the home and probe safeguards. Keep both during guard reconciliation. |
| T-6829 | The runway and watchdog changes on this tip miss its four requested outcomes. Deliver the missing comparison and soak release information from T-6271. Retain three active features whose removal criteria refer to an absent src/ layout. |
| T-10604 | 92f9b36343 already reports seven-day train throughput. Supply the missing T-12468 exact historical proof coverage alongside it. |
| T-11010 and T-11016 | Compare ef5ea9c399 and a2276bf3d3 for isolation and 69115a053f and 1bb03b3e52 for the architect skill. Prefer their existing integration. Check the original named modules on the combined build. |
| T-14399, 9084127777 | Reconciled the guard and test hunks against newer home safeguards in a65a6909a7 and 717569a1c5. Raw return had no matching acceptance. Test direct and linked access with external deletion permission. Retain non-grantable confinement. A scratch link cannot expand its target mid-check. |
| T-14435 | Retain the current ledger deadline, wrapped command check and decision transaction. Correct affected-test selection, review freshness and concern visibility in their own commits. Prior reversion of T-4306 was a scope decision. The original T-14058 request still needs bounded scanning. |
| T-14436 | Existing changes f738d52d20, eff48252cd, 0e6ee0928a, 53e9bdea85 and 1f6ca97d99 supersede old test reorganizations. Fix a new report being hidden by an earlier finding verdict with 06e982a1ac. Historical output named five failed checks but omitted 29 selectors. All five named checks passed in the focused replay. |

These are dispositions for code review. Original lanes, their return markers and any outstanding review, task or deployment obligations remain intact. A new branch resolving an old request does not make the original tip an ancestor.

## December 17 at 10:45 UTC · Candidate review on e7eebe0c2c

The exact local ancestry census found 495 unmerged refs across all namespaces including retained backups, rehearsal merges and worktrees. Trial merges against the same build found 463 conflicts, 17 unchanged trees, 15 changed trees with no textual conflicts and zero unknowns. Eight refs matched an exact sequence of historical file transitions. A historical match can have been undone. No refs were deleted.

* **201 task branches** included 199 conflicts. The two clean trials would both make the wrong change. T-12388 at 20178a62ee reverts a base sync after the intended settings changes landed. Its accepted and reviewed revision is different. The branch would remove unrelated recovery code and tests. T-14555 at 4b9fe1c1de changes the protected guard corpus. The independent, unsealed alternative is already on trunk in df8df22f0d. The original literal file criterion is outstanding.
* **27 earlier repair refs** included 16 unchanged trials and 11 conflicts, with no clean new delta. Their 19 non-merge commits outside the build included 16 matching stable patch IDs on trunk since Dec 12. The other three have corresponding trigger, installer hygiene and repository shape checks on trunk. Stable patch IDs normalize whitespace. Do not infer that all parent changes remain present or that any rehearsal merge is an approval.
* **21 current returns** lack acceptance on their returned commit. Eighteen recorded checkouts conflict, two clean results require review, and T-6864 has no checkout recorded in the open index. Its Git branch conflicts in the separate full trial. These counts are subsets of the 201.

### Reproduce the review

Run `python3 scripts/sampo_lanes.py --returned` from the Sampo checkout. This reads the current build, open index and local refs twice around disposable trials. A changed result discards the advice. No worktree content, prompt or command is returned. On this snapshot, the focused check took 1.289 s. For all namespaces run the same script without --returned. The broader command includes retained historical branches and uses the active index for task bindings. Run with --replayed to compare exact ordered transitions. Store the snapshots privately.

The focused conflict report groups 84 occurrences into 51 distinct paths. Fourteen paths occur in multiple tasks. Ten returns conflict on CHANGELOG.md, five on MASTER.md and four each on the guard, its tests and the CLI. The suggested ten rounds separate overlapping **reported conflict paths** only. Have one editor integrate shared documentation after reconciling the intended changes. The first review round is T-6829, T-14615, T-12076 and T-10604. Compare existing changes first, including fa378d67ba for T-12076 and both af969ccde8 and 208bd6bfd0 for T-14615. Do not replay a whole old branch to obtain one missing hunk. Recheck all touched paths, intent, ownership and review status before any writes. Dependencies or tests can still interact across files.

## December 15 at 12:01 UTC

At cfdee889d0, the local branch census still finds 629 original unmerged refs. Of these 562 conflict, 30 would change no file and 37 would change a tree without a textual conflict. The 204 bound tasks yielded 156 reviews, 43 reworks, 4 modernization candidates and one candidate for a final acceptance check. The latter is T-7080, which still needs the live hook evidence described below. There were no unknown comparison results. No task was closed by the census.

The 37 distinct clean results would affect 130 paths. Seventeen paths occur in multiple proposals. Nine proposals are drafts and nine tips say work in progress. Twenty-seven proposals overlap another proposal by path. Twenty-seven have at least one affected path whose contents on the build differ from their common ancestor. These groups overlap. Every proposal has at least one of those considerations or an existing task binding. A clean textual result does not settle which version to keep.

For reproduction, run scripts/sampo_lanes.py with --build and the full revision of cfdee889d0. In an empty bare repository with only the Sampo object directory as an alternate, compare that commit and each unmerged tip using git merge-tree --write-tree. Compare each resulting tree to the build with git diff --no-renames --name-only. Intersect those paths with the changes between the merge base and the build for the drift column. Each proposal was evaluated separately.

|Ref|Tip|Commits ahead|Net paths|Drift|Paths shared with peers|Recorded status or bound task|
|---|---|---:|---:|---:|---:|---|
|draft/ahead-P-3191-1794793547|30f7ae75ef|1|1|0|1|draft|
|draft/ahead-P-3538-1795096795|9a2b641701|1|1|0|1|draft|
|draft/ahead-P-4032-1795361737|0bccab3424|1|1|0|1|draft|
|draft/ahead-P-4773-1795620376|1d8d69b14a|1|1|0|1|draft|
|draft/ahead-P-5984-1795877482|9d682ee520|1|1|0|1|draft|
|draft/ahead-P-6375-1796133638|264d54fc01|1|1|0|1|draft|
|draft/ahead-P-6634-1796390333|e583f15989|1|1|0|1|draft|
|draft/ahead-P-6748-1796539480|f16c070271|1|1|0|1|draft|
|draft/ahead-P-7095-1796809808|ee4f20b4de|1|1|0|1|draft|
|fix/T-11457|6dc1b4b0a9|1|1|1|0|review|
|foreman/T-10744|ef8492a2c2|3|3|1|0|work in progress|
|foreman/T-12271|fdbd1e564a|4|2|2|2|review|
|foreman/T-12620|6456431017|2|11|8|3|review|
|foreman/T-12888|63024ebb8c|9|11|2|4|review|
|foreman/T-12969|dfb0096b80|10|7|2|4|review|
|foreman/T-13521|b8c76f7b22|2|4|3|0|review|
|foreman/T-13554|a214abeb9e|7|11|1|0|review|
|foreman/T-13604|ddb9b39ba3|2|5|3|1|review|
|foreman/T-13669|062830baf5|10|14|7|1|review|
|foreman/T-14376|499d5f2dc6|7|3|2|2|T-14376|
|foreman/T-14384|192bcd94d1|11|6|3|2|T-14384|
|foreman/T-14453|5b3d004d49|12|12|6|5|T-14453|
|foreman/T-6637|5395f143cf|4|11|4|3|review|
|foreman/T-6683|5fe5389cd7|1|1|1|0|work in progress|
|foreman/T-8285|40e9c5f253|1|4|3|2|work in progress|
|foreman/T-8296|527c29297a|4|2|1|0|T-8296|
|worktree-agent-a0988c7f13e9e42de|ca83e239a6|1|1|0|1|work in progress|
|worktree-agent-a14d2b3b837893903|70de9e4920|1|1|1|1|work in progress|
|worktree-agent-a56c891e3f2debc22|736ed3bbc6|2|3|1|1|work in progress|
|worktree-agent-a6f2c8ebd5cddd1fb|fe2d31fad9|1|2|1|0|review|
|worktree-agent-a73b247eaefa604cc|e97697e78f|13|8|3|1|review|
|worktree-agent-ab70f6282036cab9f|3954ad46d4|1|1|1|1|review|
|worktree-wf_0271409c-e84-28|de3612e75c|6|11|8|2|review|
|worktree-wf_315d858f-8c5-117|42f5e9230c|1|3|3|0|work in progress|
|worktree-wf_315d858f-8c5-122|ba564efa27|1|1|1|0|work in progress|
|worktree-wf_317f4bfd-770-6|f16f7f0898|1|3|2|0|work in progress|
|worktree-wf_3758f2e9-215-2|d20adaff03|22|14|13|7|review|

## At cd5268cf75 on December 15

Of the 126 reachable review candidates below, 93 had later edits to at least one affected path. For 31 the lane tip did not descend from the recorded starting point. T-7080 and T-10144 matched their changed paths exactly. T-10144 still failed acceptance because the CLI commands had moved. The documentation and cross-check were corrected in f648affcf1. Reachability, path equality and acceptance are three separate checks. See the [eight-lane hand merge](POSTMERGE_1729.md) for current evidence on T-14545.

## December 15 at 10:44 UTC

At a7528c6db4, 629 of the original 653 refs remain unmerged. The separate comparisons found 562 conflicts, 30 equivalent trees and 37 clean changes. Review overlapping diffs, drafts and held work before merging.

Run `python3 scripts/sampo_flow.py --contracts` in the Sampo checkout. For open tasks with already reachable branches, 291 tips were at the recorded starting point, 87 lacked clear attribution, 38 matched both review and acceptance records and 88 matched the task in a commit subject. Only the last two groups appear as review candidates. Confirm the change survives on the current tree and redo the required checks before giving credit.

For example, T-7080 is active despite 0c48c20752 landing through ef7aecd7f2. Its 63 listed criteria have six distinct values. The hook and plugin references are present and a private compilation passed. This does not measure the live Claude hook count. Leave the task open for that verification.

## December 15 at 09:55 UTC

At 8d8ddc1e2a, 630 of the original 653 refs remain unmerged. The disposable Git comparison found 39 clean changes, 30 equivalent results and 561 conflicts. Of 204 recorded lanes, 1 needs a final acceptance check, 4 need modernization, 156 need review and 43 need overlapping changes reconciled. No claim was released. The T-6560 wait, T-10489 catalog cleanup and T-10497 branch including T-10496 passed isolated checks. T-11457 remains separate for the reason in DECISIONS.md.

## Saved work check · December 15 at 08:08 UTC

At d3bf65414d the 633 unmerged refs included 42 clean changes, 30 equivalents and 561 conflicts. Among 204 bound tasks, 1 was a candidate for closure subject to acceptance, 4 for modernization, 156 for inspection and 43 for rework. No task was closed. The earlier inventory below is historical.

Ten tasks have saved edits with both the same task ID and the same branch tip as parent. Six tips have already merged. These are Git restart snapshots. A differing path means the current file or deletion differs from the saved version, including subsequent work on the same file. It does not establish that the feature is absent. Avoid replaying whole snapshots, especially generated logs or deletions.

|Task|Tip comparison|Snapshot|Changed paths|Still different from build|
|---|---|---|---:|---:|
|T-10613|merged|57fd825841|7|7|
|T-10613|merged|b891ca83db|9|9|
|T-11056|no-change|00fd18b493|5|5|
|T-11667|merged|606db42e89|5|4|
|T-12471|merged|137c438e31|2|2|
|T-13472|merged|fd60437e25|2|2|
|T-6622|merged|b5faac6075|2|2|
|T-6815|conflict|747d638f8f|434|243|
|T-6815|conflict|d277cf4f8a|6630|290|
|T-7619|conflict|a5c3d4d19c|1|1|
|T-8561|conflict|5425572f1f|266|69|
|T-9056|merged|fb6408b788|5|5|

T-10613's second saved version matched the nine edited paths in its checkout at inspection. The branch had supplied only a test. The port keeps the existing Smith worker and verification path. It also rejects failed reviewer turns. The original checkout is untouched.

## Earlier inventory · December 15 at 06:25 UTC

Build 871d29bc361d989c127595d748cae501612bd70c, sampled 2026-12-15 06:25 UTC. Run `python3 scripts/sampo_lanes.py` from Sampo’s main checkout to refresh the data. The scan uses only local committed objects and the active Sampo task index. It never opens lane working files. Outstanding worker records and uncommitted edits must be reconciled separately.

The review threshold is two days since the last commit or 250 commits behind the build. MODERNIZE means refresh and rerun checks. REWORK means inspect overlapping changes before starting a fresh implementation. CLOSE means the committed paths match and still need acceptance evidence. REVIEW means the attribution or later changes need inspection. None of these recommendations marks a task done or authorizes deletion.

Of 637 unmerged refs, 50 have clean changes, 30 add no content and 557 conflict. The 204 recorded lanes also include already integrated work. The table is keyed by task. A worker entry means the index retained a worker record, which can outlive the process.

|Task|Recommendation|Evidence|Tip|Days|Behind|Worker recorded|
|---|---|---|---|---:|---:|---|
|T-7080|CLOSE|committed paths match trunk, verify acceptance first|ef7aecd7f24a|2|1644|yes|
|T-8296|MODERNIZE|clean trial merge with changes (2 files)|527c29297aab|5|2517|yes|
|T-8907|MODERNIZE|clean trial merge with changes (2 files)|6c56bfbdc9df|0|482|yes|
|T-12931|MODERNIZE|clean trial merge with changes (3 files)|82a250b79f68|0|377|yes|
|T-13474|MODERNIZE|clean trial merge with changes (1 files)|8cd3512dc5df|1|915|no|
|T-13653|MODERNIZE|clean trial merge with changes (2 files)|82df1e6d8703|1|551|no|
|T-13761|MODERNIZE|clean trial merge with changes (174 files)|e7b57e2c2c2b|0|378|no|
|T-14205|MODERNIZE|clean trial merge with changes (5 files)|8f279edb62bd|0|378|no|
|T-14265|MODERNIZE|clean trial merge with changes (10 files)|59da935698df|0|437|yes|
|T-14376|MODERNIZE|clean trial merge with changes (3 files)|499d5f2dc6ef|0|401|yes|
|T-14384|MODERNIZE|clean trial merge with changes (6 files)|192bcd94d127|0|403|no|
|T-14451|MODERNIZE|clean trial merge with changes (15 files)|b256b28f632d|0|377|no|
|T-14453|MODERNIZE|clean trial merge with changes (12 files)|5b3d004d4988|0|378|no|
|T-5098|REVIEW|later edits need acceptance recheck|3ed24dba65ff|2|1572|yes|
|T-5743|REVIEW|lane does not contain recorded start|45878332818c|0|430|yes|
|T-5809|REVIEW|later edits need acceptance recheck|b32b73c8ac16|1|861|no|
|T-6147|REVIEW|no committed lane change|e12711f4d8d5|0|421|yes|
|T-6419|REVIEW|later edits need acceptance recheck|67c3fc652b66|3|1641|yes|
|T-6568|REVIEW|lane does not contain recorded start (1 paths)|07c1da631f50|0|5151|yes|
|T-6622|REVIEW|lane does not contain recorded start|de0bf37691c3|6|3528|yes|
|T-6681|REVIEW|later edits need acceptance recheck|6b55502f4cf1|4|1733|yes|
|T-6724|REVIEW|missing branch|—|—|—|no|
|T-6812|REVIEW|no committed lane change|e12711f4d8d5|0|421|yes|
|T-7082|REVIEW|no committed lane change|00156b3644af|1|551|yes|
|T-7819|REVIEW|later edits need acceptance recheck|a8a3e0b213ec|3|1643|yes|
|T-8128|REVIEW|shared or mismatched task branch (9 paths)|6389f7d7904e|1|5153|no|
|T-8291|REVIEW|later edits need acceptance recheck|1986d1ee297a|2|1573|yes|
|T-8392|REVIEW|later edits need acceptance recheck|f8bdcf515917|0|439|yes|
|T-8596|REVIEW|no committed lane change|77fc7635e423|0|534|yes|
|T-8635|REVIEW|later edits need acceptance recheck|c85bd7d4fae7|1|1039|no|
|T-9056|REVIEW|lane does not contain recorded start|60fdb90827ef|6|3454|yes|
|T-9627|REVIEW|later edits need acceptance recheck|478ad0899481|1|864|no|
|T-9816|REVIEW|no committed lane change|3840f9d75837|2|1581|yes|
|T-9854|REVIEW|no committed lane change|3840f9d75837|2|1581|yes|
|T-10002|REVIEW|later edits need acceptance recheck|1d386e18d816|3|1645|yes|
|T-10095|REVIEW|shared or mismatched task branch (6 paths)|4a221801521e|2|5153|yes|
|T-10490|REVIEW|lane does not contain recorded start|534a684672d1|3|1628|yes|
|T-10520|REVIEW|later edits need acceptance recheck|15c0c25957ad|1|858|no|
|T-10537|REVIEW|lane does not contain recorded start|23f36d35a46c|3|2055|yes|
|T-10613|REVIEW|later edits need acceptance recheck|8ba4a818586a|8|4042|yes|
|T-10934|REVIEW|later edits need acceptance recheck|7e6e1784b227|3|1619|yes|
|T-10937|REVIEW|lane does not contain recorded start|7c463fe969e0|3|1643|yes|
|T-11056|REVIEW|later edits need acceptance recheck|3cd2fe94bc0e|8|4049|yes|
|T-11326|REVIEW|later edits need acceptance recheck|50d5a3441b60|2|1578|yes|
|T-11545|REVIEW|later edits need acceptance recheck|50c19d3c0a21|4|1730|yes|
|T-11667|REVIEW|lane does not contain recorded start|b503c3842bda|6|3526|yes|
|T-11893|REVIEW|later edits need acceptance recheck|cc2eabe67680|1|777|yes|
|T-11901|REVIEW|later edits need acceptance recheck|0902303addae|2|1630|yes|
|T-11922|REVIEW|shared or mismatched task branch (5 paths)|3e674bc11899|5|2640|yes|
|T-12039|REVIEW|lane does not contain recorded start|bd01c8b4bc55|5|2621|yes|
|T-12088|REVIEW|lane does not contain recorded start|d11c0e41cbfa|5|2631|yes|
|T-12166|REVIEW|later edits need acceptance recheck|62c908d241cd|4|2056|yes|
|T-12180|REVIEW|lane does not contain recorded start|881a29952763|5|2620|yes|
|T-12210|REVIEW|lane does not contain recorded start|7dc12cb387be|4|2063|yes|
|T-12270|REVIEW|later edits need acceptance recheck|1291f6ee9693|4|1715|yes|
|T-12277|REVIEW|lane does not contain recorded start|dca27982ba66|5|2526|yes|
|T-12398|REVIEW|later edits need acceptance recheck|84494199b039|3|1638|yes|
|T-12427|REVIEW|no committed lane change|3840f9d75837|2|1581|yes|
|T-12444|REVIEW|lane does not contain recorded start|c81088c72368|4|2411|no|
|T-12471|REVIEW|lane does not contain recorded start|16d2f1164a49|4|2412|no|
|T-12482|REVIEW|lane does not contain recorded start|1a77b2f72599|0|367|yes|
|T-12491|REVIEW|shared or mismatched task branch|1ff509bd8da0|4|2344|yes|
|T-12520|REVIEW|no committed lane change|3840f9d75837|2|1581|yes|
|T-12521|REVIEW|shared or mismatched task branch|1ff509bd8da0|4|2344|yes|
|T-12541|REVIEW|no committed lane change|3840f9d75837|2|1581|yes|
|T-12590|REVIEW|shared or mismatched task branch|9bc65e64707a|4|1730|no|
|T-12685|REVIEW|later edits need acceptance recheck|f95cd85c208d|2|1604|yes|
|T-12731|REVIEW|later edits need acceptance recheck|bab1a9675917|2|1677|yes|
|T-12754|REVIEW|no committed lane change|77fc7635e423|0|534|yes|
|T-12766|REVIEW|later edits need acceptance recheck|cf88c2f4c5ca|4|1653|yes|
|T-12782|REVIEW|lane does not contain recorded start|71871e1478fe|0|508|yes|
|T-12793|REVIEW|later edits need acceptance recheck|0329aabaae1d|3|1643|yes|
|T-12806|REVIEW|lane does not contain recorded start|0d5fb16c7251|0|544|yes|
|T-12830|REVIEW|lane does not contain recorded start|3d34b949d123|3|1643|no|
|T-12870|REVIEW|no committed lane change|3840f9d75837|2|1581|yes|
|T-12907|REVIEW|later edits need acceptance recheck|ac23f2704427|2|1580|yes|
|T-12909|REVIEW|shared or mismatched task branch|ed6a43aab8e2|2|1579|yes|
|T-12934|REVIEW|lane does not contain recorded start|1ece1977039e|0|416|no|
|T-12978|REVIEW|later edits need acceptance recheck|d5d18714e665|2|1577|yes|
|T-12980|REVIEW|no committed lane change|8b8863a0dba0|1|778|yes|
|T-12984|REVIEW|later edits need acceptance recheck|ca9a89094da2|2|1571|no|
|T-12986|REVIEW|no committed lane change|3840f9d75837|2|1581|no|
|T-12988|REVIEW|later edits need acceptance recheck|13203c3de13c|2|1579|yes|
|T-12999|REVIEW|lane does not contain recorded start|2447af1e76da|1|772|no|
|T-13021|REVIEW|later edits need acceptance recheck|e5ec7c618f01|2|1580|yes|
|T-13024|REVIEW|later edits need acceptance recheck|e99e8c3752c7|2|1574|no|
|T-13028|REVIEW|shared or mismatched task branch|d2587fffe6b4|2|1678|no|
|T-13038|REVIEW|later edits need acceptance recheck|5d66f2592f7a|2|1578|yes|
|T-13049|REVIEW|shared or mismatched task branch|17fbf85ccecc|2|1579|yes|
|T-13050|REVIEW|later edits need acceptance recheck|9afa13965bf0|2|1579|yes|
|T-13051|REVIEW|later edits need acceptance recheck|c1021a7cb126|2|1579|yes|
|T-13053|REVIEW|shared or mismatched task branch|0be31bf63023|2|1579|yes|
|T-13074|REVIEW|shared or mismatched task branch|30eac084e274|2|1631|no|
|T-13100|REVIEW|shared or mismatched task branch|3840f9d75837|2|1581|no|
|T-13104|REVIEW|shared or mismatched task branch|8a7dcf9d24d3|2|1578|no|
|T-13105|REVIEW|shared or mismatched task branch|17fbf85ccecc|2|1579|no|
|T-13119|REVIEW|shared or mismatched task branch|ed6a43aab8e2|2|1579|no|
|T-13120|REVIEW|later edits need acceptance recheck|5c6fafd6051f|2|1579|yes|
|T-13124|REVIEW|shared or mismatched task branch|0be31bf63023|2|1579|no|
|T-13131|REVIEW|no committed lane change|3840f9d75837|2|1581|yes|
|T-13138|REVIEW|no committed lane change|3840f9d75837|2|1581|yes|
|T-13152|REVIEW|later edits need acceptance recheck|ac25fdf83429|2|1580|yes|
|T-13173|REVIEW|no committed lane change|3840f9d75837|2|1581|yes|
|T-13180|REVIEW|later edits need acceptance recheck|766ad73627f6|2|1579|yes|
|T-13185|REVIEW|later edits need acceptance recheck|ef2b331969e4|2|1580|yes|
|T-13191|REVIEW|later edits need acceptance recheck|d9573c513df0|2|1579|yes|
|T-13196|REVIEW|later edits need acceptance recheck|3501c5b0c160|2|1580|yes|
|T-13227|REVIEW|shared or mismatched task branch (1 files)|49a88ea016a7|1|1579|no|
|T-13244|REVIEW|later edits need acceptance recheck|513eabbcf5ed|1|1048|no|
|T-13249|REVIEW|later edits need acceptance recheck|dc215113cbfa|1|1013|no|
|T-13451|REVIEW|later edits need acceptance recheck|f935b5f7c787|1|936|no|
|T-13452|REVIEW|later edits need acceptance recheck|ee9ad514e1d6|1|915|no|
|T-13454|REVIEW|later edits need acceptance recheck|16d62c8c2d4f|1|936|no|
|T-13460|REVIEW|lane does not contain recorded start|4c49d4ae64b3|1|867|no|
|T-13461|REVIEW|later edits need acceptance recheck|a629a5b325e0|1|915|no|
|T-13472|REVIEW|later edits need acceptance recheck|670fc7f8fa50|1|915|no|
|T-13534|REVIEW|later edits need acceptance recheck|c13e917394c1|1|861|no|
|T-13646|REVIEW|later edits need acceptance recheck|2cc0f17feda9|1|777|no|
|T-13651|REVIEW|no committed lane change|7d88c8f33030|0|448|yes|
|T-13673|REVIEW|later edits need acceptance recheck|55c7c9d6b3c7|1|548|no|
|T-13695|REVIEW|no committed lane change|2e23eba38bc0|0|545|yes|
|T-13702|REVIEW|no committed lane change|d1eabcea9a88|0|436|yes|
|T-13723|REVIEW|lane does not contain recorded start|906e36149919|1|758|no|
|T-13724|REVIEW|later edits need acceptance recheck|7dca508c4aa7|1|748|no|
|T-13768|REVIEW|no committed lane change|77fc7635e423|0|534|yes|
|T-13818|REVIEW|later edits need acceptance recheck|141b2c15337c|0|536|yes|
|T-13825|REVIEW|shared or mismatched task branch (1 paths)|ddc0682bc523|0|551|no|
|T-13852|REVIEW|later edits need acceptance recheck|7dd6a914da7b|0|468|no|
|T-13954|REVIEW|later edits need acceptance recheck|5988d6b55632|0|499|no|
|T-13992|REVIEW|no committed lane change|0ba3d9095174|0|469|yes|
|T-13998|REVIEW|no committed lane change|cc4b81d15493|0|463|yes|
|T-14018|REVIEW|no committed lane change|0ba3d9095174|0|469|yes|
|T-14117|REVIEW|no committed lane change|8c50ae46c5f6|0|482|yes|
|T-14244|REVIEW|lane does not contain recorded start|5c09150b2287|0|464|no|
|T-14268|REVIEW|lane does not contain recorded start|39ea943ae40a|0|485|no|
|T-14270|REVIEW|later edits need acceptance recheck|59486b7e6674|0|464|no|
|T-14277|REVIEW|lane does not contain recorded start|6b98f095eb09|0|461|yes|
|T-14286|REVIEW|lane does not contain recorded start|468b2acceed5|0|462|yes|
|T-14287|REVIEW|lane does not contain recorded start|426c104b37b4|0|462|yes|
|T-14308|REVIEW|lane does not contain recorded start|00ac04b8fd64|0|436|yes|
|T-14309|REVIEW|shared or mismatched task branch (2 paths)|a2c354595af0|0|452|yes|
|T-14329|REVIEW|no committed lane change|e12711f4d8d5|0|421|yes|
|T-14340|REVIEW|no committed lane change|51a87b6c6598|0|431|yes|
|T-14357|REVIEW|later edits need acceptance recheck|46d756848aa7|0|402|no|
|T-14358|REVIEW|lane does not contain recorded start|6b38c6da31b8|0|402|no|
|T-14368|REVIEW|lane does not contain recorded start|9acc812c71fd|0|403|no|
|T-14369|REVIEW|later edits need acceptance recheck|4b5105463945|0|315|yes|
|T-14370|REVIEW|later edits need acceptance recheck|450bc641ae9b|0|404|no|
|T-14383|REVIEW|later edits need acceptance recheck|152cb01fbade|0|373|no|
|T-14387|REVIEW|lane does not contain recorded start|2f6a4bfc0093|0|400|no|
|T-14389|REVIEW|later edits need acceptance recheck|89f5d5c8380f|0|402|no|
|T-14396|REVIEW|later edits need acceptance recheck|e9e5e77dcb9e|0|401|no|
|T-14397|REVIEW|later edits need acceptance recheck|49441a9b0257|0|399|no|
|T-14399|REVIEW|no committed lane change|3fdad5e6aacc|0|378|yes|
|T-14433|REVIEW|lane does not contain recorded start|277272cfa831|0|393|no|
|T-14438|REVIEW|no committed lane change|3fdad5e6aacc|0|378|yes|
|T-14457|REVIEW|later edits need acceptance recheck|678cd7cbb4d9|0|373|no|
|T-14462|REVIEW|shared or mismatched task branch (3 paths)|67319deb188a|1|864|no|
|T-14466|REVIEW|shared or mismatched task branch (1 paths)|900b9a266782|1|915|no|
|T-14484|REVIEW|lane does not contain recorded start|4ad525e6895f|0|374|no|
|T-14488|REVIEW|shared or mismatched task branch (6 paths)|a3f9f5355f24|0|315|no|
|T-14503|REVIEW|no committed lane change|3fdad5e6aacc|0|378|no|
|T-14533|REVIEW|later edits need acceptance recheck|5f79515ddb51|0|369|no|
|T-14534|REVIEW|later edits need acceptance recheck|cd23e8fb6469|0|363|no|
|T-14535|REVIEW|later edits need acceptance recheck|37d9b8541d5e|0|375|no|
|T-3913|REWORK|overlapping edits (2 paths)|a109dd0d6aad|0|435|yes|
|T-3924|REWORK|overlapping edits (1 paths)|c9b610fad712|0|434|yes|
|T-6159|REWORK|overlapping edits (3 paths)|7e48eb0bed68|1|1580|yes|
|T-6309|REWORK|overlapping edits (1 paths)|194af261434c|0|431|yes|
|T-6349|REWORK|overlapping edits (1 paths)|4582d4f5491e|0|421|yes|
|T-6590|REWORK|overlapping edits (1 paths)|535597971fd5|0|1735|yes|
|T-6815|REWORK|overlapping edits (6 paths)|000b13056263|9|4289|yes|
|T-6817|REWORK|overlapping edits (7 paths)|3089649fc93a|9|4289|no|
|T-7179|REWORK|overlapping edits (1 paths)|9c7ade0332f0|0|482|yes|
|T-7619|REWORK|overlapping edits (6 paths)|bd2e599065f8|8|6532|yes|
|T-8561|REWORK|overlapping edits (1 paths)|33a757f64309|1|864|no|
|T-8903|REWORK|overlapping edits (1 paths)|45fa132f4896|0|1735|yes|
|T-10604|REWORK|overlapping edits (1 paths)|59391e7850b3|0|864|yes|
|T-10612|REWORK|overlapping edits (2 paths)|71fc051c571c|4|2309|yes|
|T-11518|REWORK|overlapping edits (1 paths)|5276eb7df314|0|551|yes|
|T-11543|REWORK|overlapping edits (3 paths)|a6a318d9e7f2|2|1581|yes|
|T-11810|REWORK|overlapping edits (1 paths)|51ec30bc7b91|3|1645|yes|
|T-12076|REWORK|overlapping edits (2 paths)|5239f381d206|0|778|yes|
|T-12606|REWORK|overlapping edits (1 paths)|ab2cdabaf2ce|1|1046|yes|
|T-13013|REWORK|overlapping edits (3 paths)|00d75e5caa75|0|547|yes|
|T-13147|REWORK|overlapping edits (1 paths)|689b90fd2d7f|0|547|yes|
|T-13662|REWORK|overlapping edits (1 paths)|1036e2c6e517|1|759|no|
|T-13830|REWORK|overlapping edits (10 paths)|326534170a39|0|442|no|
|T-14264|REWORK|overlapping edits (1 paths)|eef8f066c629|0|378|no|
|T-14293|REWORK|overlapping edits (1 paths)|c785ef505003|0|437|yes|
|T-14359|REWORK|overlapping edits (1 paths)|f70a44140e45|0|405|no|
|T-14366|REWORK|overlapping edits (5 paths)|22292fb0716d|0|378|yes|
|T-14367|REWORK|overlapping edits (1 paths)|7b31f05e2a62|0|405|yes|
|T-14388|REWORK|overlapping edits (1 paths)|6cc581cc581e|0|403|no|
|T-14393|REWORK|overlapping edits (1 paths)|fe601198b73c|0|403|yes|
|T-14431|REWORK|overlapping edits (6 paths)|0164509b2fdf|0|400|no|
|T-14435|REWORK|overlapping edits (2 paths)|2fcba194b2db|0|398|yes|
|T-14436|REWORK|overlapping edits (4 paths)|e8140757a0f0|0|398|yes|
|T-14439|REWORK|overlapping edits (1 paths)|2ee7a27ff1dc|0|384|yes|
|T-14454|REWORK|overlapping edits (1 paths)|7368305e206d|0|378|no|
|T-14455|REWORK|overlapping edits (1 paths)|4beaac5196aa|0|378|no|
|T-14456|REWORK|overlapping edits (6 paths)|746b81e118f8|0|378|no|
|T-14493|REWORK|overlapping edits (1 paths)|63755927ce92|0|378|no|
|T-14531|REWORK|overlapping edits (2 paths)|cc0ecd2eb403|0|378|no|

## Eight retained refs on December 15

The first survey counted 629 refs outside the build. The second looked at six otherwise landed Sampo tasks with a retained branch ahead of trunk. At ffa03924d1 there were 621 refs left, 32 integrated from the original 653. Reproduce with git for-each-ref --no-merged=ffa03924d1 refs/heads, excluding the maintenance branch if it advanced. No original branch was deleted. The earlier conflict and draft counts describe their original survey only.

|Task and retained tip|Resolution and evidence|
|---|---|
|T-12516 · 17fdc36d32|5c25d1cf41 integrates the remaining legacy switch reporting change. A duplicate changelog line was already present in the build.|
|T-9204 · 6b4f7f5343|48bd4d9f57 records a synchronization with both parents already reachable. The same task had another distinct default branch.|
|T-3971 · f16f7f0898|82f35f28e8 and 7e1e476577 retain the grade's own timing and isolate the reference output. Moving existing answers aside during a run introduced a recovery dependency. The resolved version leaves them in place.|
|T-8904 · 4b3303fbac|ddb1229a97 keeps user precedence when a profile is truncated. The proposed alternative failed the new fixture at both limits. The duplicate read is gone.|
|T-9204 · 9d12829876 and descendant 7f3409289a|c19d8a46ee keeps the current planning worker. Stable patch IDs match f55c93b3e4 and 08dbcaa7e7 respectively. The old worker omitted planners from its cap calculation. The integrated one counts planners and workers starting up.|
|T-6673 · 2f32990087|7a9367ec6d keeps the single published changelog line. The branch removed it before close to avoid a duplicate. A successful flaky rerun still cannot excuse a later failing criterion.|
|T-6640 · 81e6558c0e|ffa03924d1 keeps the console from 5c15f78fec. Its five changed web assets, fixture and server tests match 2b52db3ee5, already on trunk. The later version also passes the project root to stage and adds browser coverage.|

48bd4d9f57, c19d8a46ee, 7a9367ec6d and ffa03924d1 have identical trees to their first parent. The latter three retain the integrated version after reviewing the overlapping history. This changes reachability, which lets the landing checks consider the six tasks again. Verification, ownership and acceptance gates still apply. The isolated browser test sent a simulated reply to its own fixture only.

## Equivalent integrations at e364681f87

The 17 new merges account for 18 additional local refs. This brings the total to 50 of 653, leaving 603. For each tip, an independent Git object store with no global or system merge drivers produced the exact current build tree. I repeated that comparison against the evolving repair branch before each merge and confirmed both parents and the unchanged tree afterward. New reachable commits and blobs were screened for private terms and secret patterns. The five checked-out candidates had clean working trees. The source branches and worktrees remain intact.

|Retained tip|Local merge|Reason to keep the integrated tree|
|---|---|---|
|3edc18dd18|b79ec8bccd|Stable patch ID for plugin files matches b5d3e5e72a|
|1cd144787e|8d51fda1c2|Source tree exactly matches its merge base|
|cb00f673a8|6560e0da52|Source tree exactly matches its merge base|
|2be5cf713c|62e32e6cf6|Source tree exactly matches its merge base|
|54c40aa090|651a9cb311|Source tree exactly matches its merge base|
|7d88c8f330|df9d03431d|Source tree exactly matches its merge base|
|d1eabcea9a|78952dc957|Source tree exactly matches its merge base|
|8c50ae46c5|839bab7116|Source tree exactly matches its merge base|
|0c015d3d0f|c7c121600f|Both parents are already in the build|
|66a023748e|0eb5b6b436|Both parents are already in the build|
|4c1ec4b583|768b588dae|Stable patch ID for plugin files matches ef5ea9c399|
|b591cf14a2|d8ace7f180|Source tree exactly matches its merge base|
|a8449f137d|8e2194369b|Both parents are already in the build|
|f9f3bb8be9|c402308e94|Source tree exactly matches its merge base|
|4d6fe2ec4c|a0943c69b9|Stable patch ID for plugin files matches 3d951e562b|
|ad9a04acf1|fc64a5c420|Both parents are already in the build|
|13b911e706|e364681f87|Source tree exactly matches its merge base|

The extra ref at 388f7b04c0 is an earlier T-5534 attempt included through 2c9ff7cd41 in b591cf14a2. The final branch restored the original tree. The build keeps T-5848's later express batch behavior. No task changed status. The 58 checks before reconciliation and 146 after covered review holds, affected tests, text dependencies, changelog claims, strict verification, isolated helper launches and closure evidence.

For comparison, 47 non-merge commits matched the T-13534 test-runner change across local history. Forty-five had the same stable patch ID. That task had one pilot_fix record. For T-6149, all 18 matching first-round patches differed. A matching title or a matching patch alone cannot establish the number of model calls or authorize a task close.

For rollback, compare a retained tip with its listed merge's first parent and review the intended change on a new branch. Reverting these merges would produce no file changes. A normal revert cannot remove Git ancestry. The pre-reconciliation tree is 1985b62a0c. Do not reset a shared branch.

## Two commits from T-13521

The tip b8c76f7b22 held just two new commits. Its task has four separate acceptance criteria. The project log records a changes request on December 13 and the original checkout has outstanding edits to auditrun.py, ideas.py and test_audit_run.py. Neither committed patch modifies these files. The corresponding individual requests had been folded into T-14042 and T-14118.

A disposable checkout tested the four-file merge result against 0fe2cb75b4. With only the branch's tests present, three cases failed. With the two changes present, the missing-package case passed and two review assertions still expected an obsolete single reviewer. Requiring one preliminary call and one strong call for each new design, then zero calls for the same refused input, passed 63 checks in 74.4 s. All four resulting file hashes matched after porting.

|Source|Port|Independent checks|
|---|---|---|
|aa6f846d0c|a3537e7a44|DesignCritic, including three methods after porting. The follow-up 30f14800ee restored the decision notice at the limit. All 52 review and proof tests passed in 57.5 s.|
|b8c76f7b22|b5d0058282|MissLoop, including a separate package case after porting. A truly absent dotted module still blocks.|

The original branch remains outside build ancestry, so the previous count of 603 outstanding refs does not decrease on account of these ports. No queue item changed state.

## Stall report and T-14316

The original T-5015 worktree was clean at fe9800dae9. T-14316 requested the three module checks listed below. The private offline copy of that commit passed all 127 selected tests across 21 classes in 27.7 s. The runner can include other names that match a selection.

    python3 plugin/tests/run.py -j 2 test_steward_stall test_watchdog test_watch

The lane has 22 commits outside the build history, including unrelated changes and a revert. Its earlier accepted tip 96f14cbed8 is different. Preserve it for reconciliation. Port only the detector, import compatibility file and tests, with current CLI and map entries. Current dispatch already imports the requested action. The duplicate detector needs no change. The integration trial added duplicate and label handling, map, import and documentation checks and passed 239 tests in 32.6 s. The follow-up status filter passed 22 detector checks in 3.311 s. The number of unmerged refs stays unchanged.

## Equivalent integrations at c69ad5bd1d

The 11 local merges below preserve tree 6ef5ff2d4b5c70d627aaf3fd7782b64a509d44e4 from 18342e2355. Each independent merge-tree result matched the full build tree, both against the initial build and again against the exact previous merge. The source branches are retained. The recorded parent pair and the complete file diff were checked after each merge. All 323 tests across 42 classes passed on this tree in 110.3 s, covering the relevant test runner, assisted landing, routing, large task and documentation checks.

|Tip|Local merge|Evidence|
|---|---|---|
|68f98f2464|e5db9f1d62|Same tree as its merge base|
|ff6823f343|2563d58c2b|Same tree as its merge base|
|4baef1c6f6|97d259a421|Same tree as its merge base|
|b94b92d811|68fe8981e7|Both parents already present|
|fbb5453c9d|0b8cf1e12c|Both parents already present|
|cdcc6c8df0|f0438f469e|Both parents already present|
|83a8ed187b|59925ab327|Both parents already present|
|01b508dc5e|100f0f09b5|Plugin patch matches 0ae53851f0|
|478ad08994|ca4be71082|Plugin patch matches 0ae53851f0|
|070adec994|0e8a4542ba|Plugin patch matches bd3a165f8a|
|8fd60259c0|c69ad5bd1d|Same tree as its merge base|

A scan of objects unique to these tips flagged 15 file versions across the branches, counting the same object on multiple branches if applicable. For 14 the matched text and multiplicities were already present in the same path at the merge base. For one they were present in the same file on the build. No flagged text was added to the checked-out files.

The twelfth candidate, 3cd2fe94bc, has a live worktree with 7,958 changes under .sampo and seven plugin paths changed. Its committed plugin patch c0fb0c7b5c matches e65f40a37a. The uncommitted work still needs independent review. Nothing was staged or removed there. The 592 remaining refs are an inventory of branch histories. They do not represent 592 additional independent deliveries.

To revisit any of these integrations, create a review branch from its first parent and compare the named tip. There is no file delta to revert. Never reset the build branch to remove an ancestry record.

## December 15 at 18:45 UTC

T-13554 had seven unique commits and a clean Sampo worktree. Its pins, history, presets and local page were integrated individually, with checks on refusal paths and reference privacy. The temporary catalogue test uses the private package fixture from c8086b10ff. We retained normal production discovery. The runner change b6d825f119 has the same stable patch ID as b81d7ed694. The comparison covered all 14 paths and all 15 unique blobs, with no new secret literals found.

The common merge reported ten conflicts and one additional registry difference. The original pin helper became a direct locked check. The page test for displaying a private reference name was replaced with a stricter requirement to hide it. All other test method names in the incoming settings files were present. Merge e646e7d945 retains the exact tested tree of 424458d0cd. No source worktree, branch or task record was removed. The local unmerged branch count at the merge was 591.

## December 15 · T-12696 dashboard and T-12790 phone legibility

The merge c44ea59cb1 takes in e97697e78f and its ancestor 70de9e4920 through repair/factory-12696-review. Thirteen incoming commits added the nine selectable Factory themes and dashboard data from the hub. Seven corrections were tested on the combined tree before the merge into repair/sampo-flow. The result accounts for 64 of the 653 original local refs. 589 remain outside the branch. The count includes overlaps.

|Revision|Finding and check|
|---|---|
|9d947cd358|Raise the minimum rendered chart label size. The phone test measures SVG scaling and checks a 10 px floor.|
|f0fa870c73|Bound initial and later dashboard requests to 20 seconds. Exercise timeout, a later machine event, new data and a separate HTTP error.|
|14af718495|Wait for the page's own ready state. Capture all 40 dark and light, wide and phone pages on a simulated hub. 37 images changed.|
|a02706b2e2|Probe aliases from both color schemes, including tokens referenced by a light mixture.|
|a9e5ccc1d0|Share the chart reader between chart and tab checks.|
|922cbf686d|Send four synthetic events together. Verify a single refresh within the debounce window.|
|47ce59e507|Use the painted backdrop behind SVG text. A deliberate same-color label still fails contrast.|

I checked the original text scanner matches against the prior file versions. The same text and counts predated both the incoming changes and corrections. The 37 images came from the local fixture. There were 69 passing browser and integration checks and 49 passing design and view checks. This covers a portion of T-13537. It supplies no independent Factory review or production acceptance. T-13761 still has four uncommitted changes in its own checkout. Its additional work was preserved. No queue record was closed.

To remove the whole dashboard integration run git revert -m 1 c44ea59cb1 on a recovery branch and rerun those checks. Use git revert on an individual correction above only for a narrower rollback.

## T-10744 · Verifier progress

The clean retained foreman/T-10744 at ef8492a2c2 contained 2115e0e596 and 84380505c8. The proposed observation window passed 47 checks in 22.6 seconds. Two additional regressions reproduced interruptions on claim turnover without a pending PID and after a long observation gap. With 34a7dc0d03 both passed in the 49 checks in 20.5 seconds. Merge 09db6dcab0 matched the tested tree. The original lane was preserved.

A separate regression reproduced a competing timeout from the job registry. Revision 00537d722a ties it to the same live verifier and handles unrelated workers separately. All 58 checks passed. To undo the integration revert 00537d722a first, then run git revert -m 1 09db6dcab0. No live queue status changed.

## December 15 · Prior work in the cycle

Read the in-place Sampo task metadata and logs. Check only linked worktrees belonging to this repository with optional Git locks disabled. Compare against foreman/build at 9566008444. All three retained checkouts were clean.

|Host|Prior work observed|Decision before any split|
|---|---|---|
|T-6730|T-5009 has a builder timestamp on November 22. No recorded evidence or checked steps.|Check the actual assignment at release.|
|T-6771|T-5021 has a builder timestamp on November 19. No recorded evidence or checked steps.|Check the actual assignment at release.|
|T-6776|Tip 5fc7ee58bd is already an ancestor. The last landing log reports no audit.|Reconcile each member and obtain the missing review.|
|T-6778|Tip 4eaa742229 has 11 unmerged changes, two evidence records and a request for changes. A trial merge conflicts in measure.py.|Keep the lane and resolve the review before integration.|
|T-6779|The base is recorded. The log reports a removed lane and there is no task-named branch.|Reconcile any equivalent landings for each member.|
|T-6792|Tip bb88be8d5a has 12 unmerged changes and no task evidence. A trial merge conflicts in selfstate.py, serve.py and test_lanes.py.|Review components separately and retain all original work.|

No assignment, task, evidence record, branch or lane was changed by this inspection. A clean working tree cannot establish a passed audit.

## December 15 · T-6792 first components

Three requests have locally verified implementations from the retained branch. T-6153 is at 4fb42a8a46 with corrected write accounting. T-6582 is at 78a8e31f0f with pre-write Python validation. T-6583 is at 7172c4a446 with role-specific examples. Usage and costs are in [the baseline](BASELINE.md#december-15--repeated-tool-context-and-command-discovery). Compare a live day with 157e27f649 before judging the effect on command discovery. Retain the remaining work and the host review. The branch is still outstanding. A backlog note had parked T-10500 and T-10523 was folded into T-14079. Neither has been reinstated as an independent request.

The fourth component, T-8142, is integrated at b2078445cd. The older change compared the note with the writable index. The integrated version checks the recorded base and retains the staged and newly committed cases. T-13170 was dropped in the current Sampo ledger, so its old selfstate change stays out. T-6792 remains open.

## December 15 · Background shipping and project observability

T-5661 from T-6792 is implemented at 5aaa1c0040. The older variant lost --check, and its status could read an entire log. The integrated version preserves the mode and reports a one-line structured status. No real release was attempted. The two T-8257 proposals e334f61580 and bb88be8d5a overlap stronger assertions at 1d213be10b. Both recovery checks and the oversized-brief check passed after 7e9869a774. Keep T-6792 open for outstanding work and review.

T-6778 has an outstanding review and conflicting work. The isolated T-5223 change from c91e831294 is integrated at 0f2d31c6ce. It records IDs only. A busy writer can skip the optional event. No other changes on that branch are implied by this result.

## December 15 · Sampo idea processing

The T-6778 branch ending at 4eaa742229 now has five more locally checked implementations. T-5187, T-5178, T-5185, T-5181 and T-5189 correspond to fa0fca2af6 through 4907b11d44. The three follow-up fixes through e1c129e16e reduce local retries, preserve failed writes in reporting and avoid redundant reads. See [the observations](BASELINE.md#december-15--idea-generation-and-selection). The combined suite passed 294 tests.

T-13534 already sets FOREMAN_STATE_FALLBACK=0 in plugin/tests/run.py. This alone does not attest to every older fixture. Leave the automatic cleanup proposal T-5316 out during preservation of retained work, and keep the unrelated interpreter gate unchanged. Retain the host for independent review and reconciliation. No live task was marked complete.

## December 15 · Spend and retrieval components

Two archived proposals from T-6792 have useful parts for this mission. T-10523, folded into T-14079, is adapted at b19cd5caca and 58001572e8. The prototype would have counted kept lanes as finished and combined every project's spending. The T-10500 evaluation is adapted at aee55d38ef and 091c6c5539. It stays offline, with no lookup switch. Both original requests remain dropped. Their host and the consolidated budget task still require separate review.

## December 15 · Budget components

T-14079 incorporates earlier requests. Integrated the spend controls from T-12954 and T-8111, project identity from T-6076, judge timeout handling from T-10099 and builder accounting from T-9024 in a678856193 through 938ef244b8. T-12295 already has a timeout regression in test_lanepilot_fix.TimedOutRound. The complete window check at b3c2f0e81a is a separate finding. The source of the T-12292 external census remains unconfirmed. Keep the combined request open for the remaining checks. No live task or branch was discarded.

## December 15 · Lead and worker signals

T-14079 includes the T-10879 gap in cost comparison, now covered by eaccac51f4 and 949a21494c, and the T-8507 question outcomes at bb44548c59. T-8436 already has the T-7661 overlap test and T-7686 archived squash test in test_cost. Both ran in the cost selections. The combined request remains open. Handling of router totals with modelUsage already exists in budget._claude_usd. Missing model identity, models outside the configured local pool and the lead's unpriced rows still need reconciliation.

T-12823 has a tested implementation for combining complementary edits using Smith's existing search budget. Parallel proposals across pools and automatic invocation on a second failure need separate qualification. No task status or stored score has been altered.

## December 15 · Holds, intake and merged work

A new read-only merge-tree census against 1dd6a02608 found 588 unmerged tips. Of these, 558 conflicted, 29 merged with changes and one merged without a tree change. The latter, 3cd2fe94bc, still has a dirty checkout as noted above. Among the 204 task entries 4 need adaptation, 157 review and 43 rework. Keep the original branches, including the 29 conflict-free candidates, until each change has current checks.

The T-10243 hold explanations on foreman/T-13604 (ddb9b39ba3) were adapted at 2b1faf6e87 with corrected remedies and the missing status output at bd0c50d7a3. Leave unrelated removals and permission changes from 3edabf34 separate. T-14384's cache-cost origin request is already represented by f0f54a0a39. T-14297 overlaps T-14294 and the earlier d3c88a0b5e on foreman/T-14366. The current train releases the lock already. Exercise both actual CLI paths and check the time on each close at 5e50eaccca. No task was closed by inference from its branch or from this review.

## December 15 UTC · T-14384 integrated

At b718812e53 the T-14384 branch had eleven unmerged commits. The split between T-6050 cache diagnostics and T-14272 ledger handling was visible only from the whole history. The current task numbered T-14400 does not match the ledger work under that number in the branch. The proposed tree b0a1a9d040 passed 126 checks before merge 8d6ca72c60. Four additional fixes and tests address problems revealed by review and replay. T-14305 still lacks independent proof of the hash immediately before the short record.

## December 16 UTC · Dashboard and wave 3

Adapted T-12969 and T-14295 from the application ideas on foreman/T-14264. Left the screenshots, unrelated panel changes and older cache implementation on that branch. The live branch samples waiting lanes and pending approval tasks instead of using landing and ask events as substitutes. It includes measured context averages. See [the basis for the counts](BASELINE.md#december-16-utc--router-and-batch-history).

The [40-lane reconciliation](WAVE3_OUTCOMES.md) distinguishes launch progress, branch work, pending merges and current task status. Unfinished work and partial returns remain separate from proof.

## December 16 UTC · Forecast and CI trials

The w3-04 implementation at 8db1df13c8 and w3-16's uncommitted forecast both target T-10242. Adapted the former at b3c508c615, added proof checks and reused the existing evidence rule in the runner report. The linked split tasks name different files from the actual feature. Their task states and both original checkouts are unchanged. The remaining CI change on w3-16 addresses a separate issue in the older T-6759 batch. Adapted the cause key at cf60bc31c4 and protected joined briefs at e9c14e1391. The unrelated Moonshot assertion was excluded. No batch was credited or closed on this basis.

## December 16 UTC · Two assistants and interrupted work

The two maintenance worktrees were isolated from suspended Sampo lanes. Only the indicated changes and their tests were integrated. No lane or task was marked delivered on this basis.

* 19f9e6ac15 contains 0b684fe5dc for lane limits in help, 75d4b39016 for Cargo cache markers and symlink refusal, bb451ea489 and 0a4925fb35 for the release-note readers, 1981291e4d for T-8906 from interrupted w3-09 and bacffcc53a for command help. PR checks require an explicit scan. Only failing checks on open, non-draft PRs qualify and repeat triggers are deduplicated. No live PRs were queried. T-9385 already used the common local-first decision.
* 43db5a3ff3 contains 36f06fe4c7 and 4c65df2c37 for T-5646. The detached approach from T-6816 and the interrupted w3-12 work informed a supervised handoff. Keep the existing lock, task checks, deadline and journal. Reject an endpoint or task that changed before launch. The stopped checkout's work in progress stays intact.
* 0cc070dcaf adapts interrupted w3-14. 53213f3a53 refocuses a previously started task. d7cf5f1840 clears a missing checkout's stale lane record after rechecking the branch, locks, owner and path under the project lock. It preserves the branch for the next lane creation. It leaves checkout removal and global pruning out of this recovery. 903eadc392 records `task set --log` with the edit. a502b5d012 and 6afa92554e distinguish landed asks from waiting work and test that the parent's integration commit earns no delivery credit for the child. The additional T-6312 cost ranking and unrelated ANDON index changes remain outside this port.

## December 16 UTC · Review and diagnosis recovery

The first review merge 6643020f97 took 7373115a5e (T-13900), 74d84bc29c (T-9280), 84a009b90a (T-10051) and dd48393438 (T-6011). Local pilot confirmation cannot go back through local-first routing. The first unavailable backend stops further local lenses. The transport may still retry that first lens. Timeout enforcement depends on cooperation from the transport and rejects late answers. The dispute judge has a 64 KiB input ceiling, a 4,096-token output request and no lane tools. It requires findings visible in the patch and checks the reviewed state again. The script inventory distinguishes same-named modules by relative path. T-12364 lacks outcome-linked samples. T-13032 remains open.

Merge ccb90b2d52 recovers T-6864 from interrupted work using 744c92f1e2, 30e3a3f54a, ab56454394, 02b925a6ac, 0d73376183 and 1d615f6520, plus 8c12712243 for home and cache access. The earlier 6739835879 was not merged wholesale. The report uses a 28-day window. Recall checks the last 5,000 ledger entries, up to 40 proven candidates, and omits the pointer when it cannot fit. The replay uses the first recorded brief decision. Earlier files and post hoc edits cannot establish exposure. The two-failure probe is advice. The three-failure stop remains separate.

Merge 9b02b573c3 takes 8b4f80aa3c for T-5033. Comparing the strict write inventory with b6f32c391b isolated four additions in jobsreg.progress, lanes._collect_builder, moondraw.promotion and moonstore.snapshot. The change places those four and jobsreg.add without any new classifier exemption. Promotion refuses linked locks. An alternate store can be read without writing an index to it.

## December 16 UTC · Factory and recall follow-up

Merge 3a6f7dd250 integrates 540561fceb. The provider tests cover pinned directories and refusal of ambiguous key paths. The reviewed package includes the other installer and report changes. See bffe9fa22c and GAPS.md for the local review and the protected merge requirement.

Revision 1d14bdcfe8 supersedes the 5,000-entry limit described under ccb90b2d52. The recent tail contained no usable proof despite 684 candidate fixes. The new lookup uses incremental proof accounting with a 28-day cutoff. Five pointers surfaced in 681 held lookups. A pointer alone cannot close a task.

## December 16 UTC · Test runner compatibility

Run `python3 -B scripts/sampo_lanes.py --runners` from Sampo. The read-only check reads the commits of registered numbered task lanes beside the main checkout. It screens each distinct runner file with the current Python state-write rule in one neutral lane. The review list flags a possible refusal. Missing, linked or oversized files are unknown. No lane code runs. This check does not inspect uncommitted edits, run the environment rule, grant access or prove a task.

Of 754 registered task lanes, 506 needed review and none were unknown. There were 81 distinct committed runner files. Separately, a read-only sample of the on-disk files grouped by SHA-256 found 95 distinct bodies. Replaying those bodies in T-5015's context flagged 61 versions covering 504 lanes, including all 60 versions with the old named mirror constant. These measurements differ in both source and evaluation context. Do not infer that only two lanes have edits.

T-5015 at fe9800dae9 lacks 2542d4de76, which adjusted the test runner to use the state prefix at each comparison. Its detector has already been ported. Preserve the earlier checkout. During recovery compare local changes and outstanding task criteria, then use a current Sampo lane for any necessary port. Check the focused command under the actual worker identity and run the corresponding tests before accepting any work. A copied runner in an unrelated repository can still require permission even when its source matches.

## December 16 UTC · Astra contribution count

I counted the distinct non-merge commits directly recorded as commits on repair/astra-queue and repair/astra-recover since their creation at 93a5dae993. I checked membership with git rev-list against each checkpoint. Reflog entries from fast-forwards are excluded. The cumulative counts avoid double counting overlapping reports.

|Build|Queue|Recovery|Combined|
|---|---:|---:|---:|
|6dc5e152ab|8|7|15|
|4f3d65d0bb|13|14|27|
|b791401932|14|14|28|
|cb7b7d2881|18|16|34|
|f4faf3cb96|20|18|38|

The union of file paths changed by these 38 commits was 90, including test files. These are code changes. No live task was marked done from this census. The latest queue merge 247caa0b22 contains 8c87388c8a and 7c9ade7066. The recovery merge f4faf3cb96 contains 2e2d3ca061 and 426b869571. The four changes address T-12447, T-10154, T-14275 and T-11640. Existing handling already distinguished some reports under T-12801. The T-12106 change now raises a saying on a young captured task and files the FIX once it goes idle; test_concerns_repeat.SixSayingsWeek replays the six sayings and the current code acts on each from the third. The historical cause, before T-12106, remains unproven.

The isolated queue selections passed 57, 97 and 94 tests. The recovery selections passed 33 and 65 tests plus 4 and 14 postcommit checks. The combined 38-class run passed 323 tests in 134.5 seconds with two test workers. These counts overlap.

## December 16 UTC · Acceptance replay

The 85 landed main queue records contain 232 nonempty acceptance command references and 191 distinct commands. Twenty of the last refusals mention a failed full run. This is historical evidence, not a count of current failures. For the bounded replay I selected only straightforward runner names and optional test filters. I resolved the named classes and matching methods on 7dc399ba0f and ran their union in isolation. All 32 criteria selected at least one test. The sorted case manifest has SHA-256 `93e13f1f33b996621cf98b2a5707387ec6e69d7dc93b018b2969b5c8cc8b6e4f`.

|Finish preview outcome|IDs|
|---|---|
|Ready for full checks|T-12311, T-10453, T-12456, T-12250, T-11482, T-11985, T-11405, T-11386, T-10517, T-11954|
|Missing audit or changelog|T-10666, T-6483, T-10495|
|Need documentation and a lesson|T-10499, T-10510|
|Need documentation, evidence, a lesson and cause of the miss|T-8609|
|Need evidence, review lens and numbers|T-12441|
|Outstanding capability issue|T-5841|

The preview used 9d0bd75b00 with the strict criterion changes in c6e7454590. A successful preview means enough information to start the checks. It confers no receipt. The 433 methods across 52 classes passed. A full proof may still fail, including on a rule outside this selection.

Only foreman/T-8296 was integrated in full in this batch. Selected changes from T-8367, T-8403, T-14292, T-14531, T-14451, T-14453, T-14456 and the T-9032 backup retain their own integration commits. The 586 older refs still outside the repair history include duplicate or superseded work. Their count is independent of the number of tasks. No refs were deleted.

## December 16 UTC · Branch census at 94787d7c08

I reran the merge-tree comparison from scripts/sampo_lanes.py against a pinned build in a disposable bare repository. I omitted the three active repair refs. All 586 remaining refs were compared, with 562 conflicts, 23 clean changes and one identical tree. Nine of the clean refs are speculative drafts. The identical tree is 3cd2fe94bc, the T-11056 checkout already identified with additional uncommitted work. Leave its live worktree and history intact. A clean textual merge still needs semantic review and tests.

Of the bound tasks in the active index, the existing lane checks identified 159 for review, 44 for rework and one clean candidate for modernization. That candidate is T-14376. This is a smaller population than all retained refs. Some names belong to a stopped or dropped attempt, or carry different work from the named task.

The agent branches through 94787d7c08 account for 46 queue commits and 39 recovery commits across 133 paths. These are unique ordinary commits created on the two branches and reachable from the repair build. The increase from 67 to 85 does not imply 18 task completions.

## December 16 UTC · Branch census at 46ade68f02

A disposable merge-tree pass over 584 original unmerged local refs returned 565 conflicts, 18 clean results (nine speculative) and one identical tree. The lane scorer found 160 active candidates for review and 44 for rework. Workspace refs belonging to the repair team are excluded. Those counts describe different populations.

* Original foreman/T-14376 (499d5f2dc6) and foreman/T-12271 (fdbd1e564a) landed in full before the scan. Reviewer tip 3954ad46d4 landed in full after it. At da3c3b5090 the unmerged count is 583. Tests ran in private clones and a temporary index verified each proposed merge tree against the tested paths.
* The two repair agents contributed 56 queue and 49 recovery commits through da3c3b5090 across 148 paths, up from 85 commits at 1e7252a12c. Count unique non-merge objects created on those repair branches and reachable from the given build. This excludes synchronizations and other authors' older commits brought along by merges.
* T-8608 tip ba564efa27 expected dictionaries in place of finding tuples and would have counted a blocking lens as clean. Port the ambiguity, attribution and bounded payload checks to the current format. Keep the original ref. T-12620 tip 6456431017 holds a wait command from T-5593. Restoring wait does not implement queue visibility.
* T-5007 tip 5708857c35 requires a separate reconciliation. Its old _close_on_big writes a done status directly after a parent-branch merge, even when no affected suite ran. Its trunk training path has since changed. Keep the original work and require evidence before a child can close. A clean retained subset at 736ed3bbc6 alone supplies no working train.
* The identical 3cd2fe94bc still has a checkout with separate changes. The count leaves it untouched. Stale tests, changes to trust and partial work stay on their refs until their intent and current behavior agree.

## December 16 UTC · Proof and queue integration at b5f15f2e80

Since ec00d43147, 41 ordinary commits and 11 merge commits changed 49 paths. The two agent lines contribute 130 distinct ordinary commits cumulatively, 72 from queue and 58 from recovery across 165 files. The count includes only commits created on the agents' own repair refs and reachable in this build. The number of unintegrated original refs remains 583. Agent commits and a recovered change do not close an old ref by ancestry.

* The original T-8668 forks attempted automatic disposition of captures. The shipped daily pass instead records a review without silently promoting or closing anything. In a copied snapshot, all 16 stale captures were already assigned or batched. The first apply recorded 16, the second recorded zero. The brief and archive digests matched before and after.
* T-8689 forks fd2aa2ea08 and 3bd1658ebf partitioned a proposed footprint. Neither demonstrated launch, integration and verification. The old sweep could treat a replay as a pass and edit source records. It stays on its original refs. T-8688 grouping and T-9986 splits retain actual checks and ownership. Children created by the explicit split script still require parent reconciliation.
* T-5007 is being tested separately. Only a reviewed parent-branch move with real gate evidence is suitable for integration. Direct assignment of a done state from the retained fork is excluded.
* The T-0012 failure retained only the summary. c9b607041e keeps the lane IDs and refusal tails needed to diagnose a recurrence. The separate deferred-close reproduction involved a sibling changing the tree during publication.

## December 16 UTC · Branch reconciliation through 3bbd46afd9

The 38 ordinary commits and 15 merge commits reachable since 071f244bfc change 51 paths. Of the agent-created ordinary commits since the repair began, 80 are from the queue worktrees and 69 from recovery. These 149 commits touch 179 paths. The count excludes hand-resolved merge commits, imported history and the lead's commits. There are 580 original local refs outside the build after excluding repair branches. A ref count includes multiple refs to some trees and cannot measure remaining tasks.

* T-5007 now has explicit checked child waves and no trunk shortcut. The divergent tip 5708857c35 remains outside history. ab3f247ecd brings in the corrected implementation from dca265e6ac without the original direct close.
* T-3913 a109dd0d6a is an ancestor through d843dceca8. Preserve the denial when a gate is unavailable. The original candidate could start a local job without a permit.
* T-8453 932c73351f is an ancestor through 16b45a4c27. Its parent brief was dropped, but T-8198 remained planned. The result covers real archival history and independent merge data. The disclosure in the release notes leaves T-8244's missing recorded checks open.
* T-14439 2ee7a27ff1 is an ancestor through 7c5bf649cb. Its four commits were adapted for attribution, retry timing and anonymous failures. The original failed ten negative cases. The corrected version passed 189 checks and the postcommit acceptance replay. An unrelated lane landed under a hold. A repeatable inherited case recorded the earlier culprit after 601 simulated seconds. Do not infer a real elapsed time from the fake clock.
* T-13502 900b9a2667 would change the required subject recognition and the newest-20 rule. Only the compatible opt-in landed in 3bbd46afd9. The actual commit d5119972ab already names T-12163. The new option helps when a commit names no task. Keep the divergent branch outside the ancestry count. 83 targeted and 20 postcommit checks passed.

## December 16 UTC · Branch and queue recovery through 6ee4a5d822

* Since 62e06dc8f5, 27 ordinary commits and 12 merges changed 57 paths. Across the full repair the queue agent contributed 85 ordinary commits and recovery contributed 73. All 158 are reachable, affecting 188 distinct paths. Count unique commit objects made on the six repair branches using their local reflogs. These counts exclude explicit merges and are not task counts.
* T-6666 at d55236933f is now an ancestor through d150cdef49. Eleven conflicts were resolved against the current controls. The tested prospective tree and actual merge tree matched. This removes one more retained tip from the unmerged set, now 579 original local refs.
* T-8288 and T-8403 contributed reviewed changes. Their old tips remain outside history. The integrated patches preserve the hard backlog ceiling, ownership checks and single writer. A queued request is no promise that the runner will stay up long enough to start it.
* db2a3492ed and 27c02d1b17 supplied targeted release and train work via the retained backup branch. The unrelated external session notification changes were excluded. T-6821 supplied four groups of regression tests. T-6682 supplied checks for typed instructions and the evidence option inventory. Neither old tip is a complete, tested delivery.
* T-6821's unconditional 15-minute wait would break the current explicit recovery tick and delay unattended recovery. That policy change remains open. No retained branch, task or lane directory was removed.

## December 16 UTC · Exact changes through a4a87695e6

At 2c0028479d the fresh scan excluding temporary repair refs found 579 unmerged local refs. A previous checkpoint counted 580. The comparable count here uses refs/heads only and excludes repair/*. No deletion was used to reduce it. Of 17 preliminary matches, three mirror restores had multiple possible earlier applications and a fourth tip, 401ddc7f60, still had a checkout. The strict pass took 0.805 s. For all 13 remaining refs I checked active lane bindings, retained files, message redaction, full raw Git transitions and parent order separately. A later revert to the starting file would exclude a candidate. I ran 412 tests in 42 classes at 1bcc38ab0c in 156.5 s and added the review tool and its tests at d9b8aaa663.

The ten merges below record the exact historical changes. Git retained the current file tree on every merge. The 13 refs cover 18 distinct commits. Two aliases to 10f949b764 and the intermediate 4d5c8e8bf9 are included via 5ff0f1573d. No branch, checkout, task or receipt was deleted. A second strict scan at a4a87695e6 found **566 unmerged original refs** and just the checked-out match. Recording ancestry changes Git's future merge base. No content rollback applies, and ordinary reverts cannot remove parent links. Use a new branch at d9b8aaa663 to reproduce the prior history.

|Merge|Original tip|Subject|
|---|---|---|
|e8d326f0b7|e82bb5ef76|T-2630 repeated definitions|
|d47b37e985|bbbd31e697|T-5444 map removal|
|e9ee3f1e4d|412a23474b|T-5733 landing refusals|
|c6c24a62dc|6f19e6848a|T-11060 hook imports|
|a8b8989313|933f40f07a|Site and export checks|
|d4e263367d|5763d6a9aa|Session and worker checks|
|6d8d31c706|5ff0f1573d|Worker transport and scheduling|
|fad33cfe80|f6d664f1ec|Fixture isolation|
|3a5f4e88d9|8d68a8abe8|T-11020 acceptance and integration|
|55a2dd3fdd|2a40679cb6|Shared temporary test isolation|

The working fixes for T-3630, T-3650, T-5316 and T-12969 recovered compatible portions of retained work. Their original branches have unrelated history or superseded behavior. Keep those refs. In particular, 3bce60f1cb hid the actual proof ID ordering problem, 5370b04bd1 would strip offline restrictions and 2d357f7885 did not reserve a disk action atomically. The T-12888 layout change still needs an independent render and focus comparison.

## December 16 UTC · Additional patch comparisons

From a716bd2a13 I inspected 566 remaining non-repair branches using a second comparison for equivalent changes with shifted context. A zero-context verbatim patch ID was a candidate filter. Of 2,090 ordinary commits outside the baseline, 75 had a match. Only three branches matched over their whole linear histories in order. One, 401ddc7f60, was checked out and remains untouched. For each of the other two I compared the full change lines, paths and function labels after dropping blob IDs and hunk offsets, reviewed subsequent edits and ran six long-plan and returned-builder tests. Both merge trees equal their first parent.

|History merge|Retained work|Existing changes|
|---|---|---|
|2e090bef35|84ea8ea33d, T-5864|74f13b8c04|
|9762a343b2|b69498b758 then d86f22f67d, T-4506|5233b55f14 then 77ee8f4a79|

At that step 564 original refs remained outside this line. Matching an individual change does not establish that siblings, conflicting edits or retained working directories can be discarded. No refs were deleted. A revert cannot remove ancestry. Compare a new branch at the first parent if the history needs auditing.

### Full changes inside larger commits

Of 564 remaining tips, 218 were checked out and 346 unoccupied. For 144 short, linear, unoccupied histories I compared every changed line by path, function, sign and multiplicity with earlier commits. I then checked that the entire normalized patch was an ordered subsequence of a single earlier change, including every path and hunk label. I read the extra changes and current implementations. Eight refs matched the initial filter. I excluded 7870cd1b2c, a deliberate rule ablation whose deletions also appear in the unrelated move of the rules file at d35c4ddb98.

Forty-one focused checks covered held starts, close fields, launch refusal, quick merges, architect routing, formatting and ship priority. Eight further checks covered land stop, ship confinement and scratch trees. They passed at b6c7f873da. The six merges below have exactly that tree. The two names of 8fb197ba8e represent one commit. This reduces the outstanding count to 557 original refs, 218 checked out and 339 unoccupied.

|History merge|Tip|Containing commit|Reviewed difference|
|---|---|---|---|
|b42d750e23|37766b8976|708a4d910f|The full change also waits on an event in the held-start test. Today's release_empty_lane preserves work and resumed lanes.|
|5d7ef9bdfe|8fb197ba8e|bcae27b1bc|Quick land plus the test runner's call classification.|
|1bb03b3e52|f333136f66|69115a053f|Two additional notes in the architect procedure on patching and duplicate claims.|
|17a87b6937|bfc51d9311|4fe9f86177|The later tree also handles an absent subpackage.|
|b739e93154|55e80114d0|80ca1306b1|The merged-lane set is separate from check starts. The larger change tests builder-specific close records.|
|ef6c99adb9|6e9eedf7bf|94e3263838|The later code also calls the priority helper from the ship suite.|

## December 16 UTC · Reviewed replacements through f9ae433383

Eleven history-only merges cover twelve more local ref names. Each retained snapshot was reviewed with its current replacement. These decisions keep the implementation on the repair branch, including the intentional differences below. They are not claims of byte-for-byte patch equality. The source refs were unoccupied and unchanged. The tree hash before and after each merge matched. The six earlier tips each contributed one ordinary object. The final five merges include 15 ordinary objects and two internal merge commits. The 5b78538982 and f9ae433383 trees match.

|History merge|Source|Decision and check|
|---|---|---|
|ce1d4a4370|cc64aca58d, T-3505|Keep busy-store exit 75 separate from a real timeout. T-3929 and fecf743ea3, NightStops and StoreLock.|
|cb02d88bcb|03c78897e7, T-3842|The same checks preserve the timeout streak across a busy skip.|
|781c533fbc|cd7b52e3e5, T-10017|Duplicate stopped work covered in 411e87d4ae and 308517be43. ScopedGapRetry and PlanHeads exercise the next planning turn.|
|2ef9faefd8|53657f4a66, T-7195|cb1cb359c5 limits writer contention across attempts and never repeats a callback that has already run. See test_core_lock_default.|
|176b987c64|fcb64b600c, T-7061|2c4ca249cd and 3251ca84ca preserve the watchdog limit and restrict uninstall to owned services. See test_sentinel and test_uninstall_run_units.|
|f24d453a4d|77803d0330, T-13534|503b090aa5 budgets the copy and stages private data. See test_core.FallbackCopy. Source data is retained.|
|1e8ff7b96d|b3fa17fa61, T-3555|The current T-3612 suggestions in 52aa736f11 include wiring for where. Typos covers all three prompts.|
|32078480a4|d762f0b0b8, T-2746|70f2b836f4 and da264708c9 implement the migration and restrict agent calls to dry runs. See test_migrate.|
|437fbe7e82|39d89f9a4c, T-6760|The current fixture mocks lane_base. fdb97b3963 moves the direct entry point below the fifth test. The old task_base mock is obsolete.|
|3f686fc2b4|4842ac9e4d, T-4380|ef82cedf36 and 657618fa94 handle partial replies and count finished steps. See test_smith_cut and test_smith_carry.|
|f9ae433383|fd3418502b, T-5860, including 36d2eff0ef|e973ae971f and 179cba71a7 check live pilot identity without scanning every project and constrain leases and tool permissions. See test_pilotsig.Confined and HeadlessEdit.|

Original refs outside the build fell from 557 to 545, including 218 occupied worktrees and 327 free refs. T-3926 still has unrelated rule and evaluation changes. Its replacement uses project-scoped reboot records without process-name signals or blanket syncs. T-5083 and T-5085 contributed adapted tests and behavior. Keep their original refs for review. T-5088's proposed replay of a running guard is deliberately excluded. The operator can compare any history merge's first and second parents without rewriting history. To see the prior graph, branch from the first parent. A content revert does not remove ancestry.

## December 16 UTC · Reconciliation from 1c597cb919

Seventeen single-tip history merges reduced the count from 545 to 528 original local refs outside the build. Of these, 218 have worktrees and 310 are free. Each merge below kept the same tree as its first parent. The tip had no occupied local alias, and I verified the unique ordinary commits and any merge resolutions separately. These decisions preserve current behavior. They do not imply that every old proposal should run today. Inspect both parents to recover the proposal. To view the previous history, use a separate branch at the first parent. Content reverts leave ancestry intact.

|Merge|Tip|Decision and evidence|
|---|---|---|
|8e4bcb15aa|147c64915a|T-9304 both parents integrated, no new resolution. MergedHandClose passed.|
|926de495ea|e889cea998|T-11091 both parents integrated, no new resolution. test_workers.Unreachable covers disabling a worker.|
|059d00ec17|38a9415fa2|T-10590 both parents integrated, no new resolution. Current test_fastmerge passed.|
|3d8f1763e8|f103afb61c|T-5771 contains literal conflict markers. Current focus refusal keeps lead-only control and the 8b450a3445 plan-gate log. Verified with cardmine and plan gate examples.|
|bcc13de807|a3913257a9|T-10069 the current examhard entry uses the renamed qualified path under the byte limit. Verified the map.|
|9d54d55185|acdba7bbeb|T-5378 includes b1c2692579. Current moved-state fixture ef5ea9c399 uses journals. test_state_override.Overridden passed.|
|fed1509f3d|bca045a540|T-3509 gauges already read data at 7ef7b2280b. A missing required field fails instead of silently disappearing.|
|4a527ece72|465fe28cb2|T-6745 recovered the review base at be4503bcc8. Keep fresh batched reads from d325e135f5 over a proposed 30-second stale cache. See test_concerns.Fold.|
|9be23059d5|30b2848086|T-10438 the old test-only tip expected repeated changes and raw normalized messages. The current pilot waits for the next commit, uses a digest and keeps faults separate. See ChangesNeeded, Unparsed and SweepExceptionBound. The occupied descendant is still separate.|
|01d6e1ca5b|6dc1b4b0a9|T-11457 the test requires an unsupported direct rewrite to invalidate a cache that only inspects folders. The recorded decision 3a7589cc6c requires atomic saves. Preserve the performance contract and test_report.BriefStatBound, including archive updates.|
|3364f06a45|5fe5389cd7|T-6683 db22ecd5ee uses synthetic inputs for loop-local reads and verifies persistent changes are refused. The old service-specific example stays out of the suite.|
|9b22adb047|143d563aee|T-5025 a failed creation already covers the missing case. Added a distinct existing parent with no children in 0771884ed7.|
|5bfb1d0809|ba564efa27|T-8608 ce4e0f1db4 and ReviewerAudits cover unbound findings, clipping, missing and ambiguous paths.|
|1c85e55864|c51890cf8f|T-3955 keep 31cb558c66. A stub sends both dash-led payloads through the actual destination parser. The former delimiter position no longer fits the parser.|
|15487d759a|0005da3669|T-8690 the attributed rebase bf3ab3f3e7 and subsequent 09e05ebaea, 041359df51 and d4ed1630e9 retain the quality checks. Verified with the pilot quality, brief and recovery suites.|
|fb58506be6|cd1e138637|T-2059 four checks still scanned on a cold read, in different places from the old patch. cda39f2916 resolves these while preserving the separate slot read.|
|1ece762e0c|f19f2b68ee|T-3811 the old idle probe lacked a session cookie and opened a slower stream for a hidden tab. Measured authenticated connections and tested suspension, restart and atomic invalidation in af3ad053dc and 1d33e50d47.|

A second local name points to 72bd639143 from an occupied T-8348 checkout. I left both refs unmerged and ported the remaining Smith exemption issue at 09c5f7629f. Current T-8771 lease checks still govern stale briefs. The original T-5183 checkout also remains occupied. Its vector representation informed a2b8db8ac5. Work from 27f6a6ef44 now includes start deferrals and week-old indicators via 5eb7f3f83b and dce9af02ff. The duplicate T-3034 branch 3a411ba7a2 records an explicit instruction to keep the prototype aside. Current Network and Forge checks ran on the integrated view.

## December 16 UTC · Nine single-commit tips accounted for after e4e0d625f5

Each incoming commit was the entire remaining range on an unoccupied tip. Each history merge was checked against the same tree. No branch, worktree, task record or local edit was removed. To inspect or reuse old behavior, branch from the recorded second parent and compare it with the first parent. Port any wanted difference to a fresh branch and retest. A history-only merge has no file delta to revert. Reverse actual implementations via REPORT.md and leave published history intact.

|Merge|Original|Disposition and check|
|---|---|---|
|82d63a5adf|ca83e239a6|Only an old ANDON about the description cap. The skill shipped at 6b94bdc4f1. test_show_it and test_docs.Skills passed without raising the cap.|
|58046440b7|287f6bb373|SpeedStanding, SpeedStandingAccept and ShipNoWait passed. The current policy distinguishes reachable blocking calls from measured notes. Kept the later call-path rules.|
|d40b3345c1|cdfe90c97d|ExpressTrainsTogether and ExpressLand cover live grouping, batch limits and gated priorities with 9c10106f4c and 7209b2fcf6. A separate descendant with much broader work remains outside.|
|3387f47960|994d4f59de|BusyFixLine exercises interrupted ledger replay and loss reporting. Grow.test_gpu_wait_is_counted_once_for_failed_and_retired_workers checks the current implementation. Kept bb2ab32f3c and 44959f4935.|
|53a34ea428|f6b3411aba|One original exclusion was missing. 5f0554a749 fixes it. LinkedTestsMustHaveRun accepts system PATH while refusing PYTHONPATH.|
|fc05016d5e|a211fe9c2e|Current marker and interrupted merge tests passed with the later Git-object implementation at fed38cb5e9 and 5bda9d038c.|
|b2cbfedbd1|40e9c5f253|GatePipe and Compact passed with 5f1ba9f12c and 065cd951ff covering quotes, pipes and redirection.|
|f168bc2846|2ac544ce35|bfe3d9bb1e and 1018a0300a cover skips, preserve relayed comparisons and settle empty test plans. All 130 shadow checks passed.|
|5564d91d4c|d0c309f529|The five AffectedGate cases and MapShards confirm the later d6e858f5bc and 394e57a127 retain evidence only for tests actually covered.|

The original population now has 519 refs left outside, 301 without a checkout and 218 occupied. These are refs, not distinct implementations.

## December 16 UTC · Six reconciliations through fbdca9a539

Each incoming tip had one unmerged ordinary commit and exactly one unoccupied local branch. I checked the current behavior against the original change. The merges record the second parents while retaining the exact tree of 5183c981dd. No checkout or branch was removed. There are 513 original refs still outside, including 218 with checkouts. Separate aliases can point at the same work. To recover a superseded change, create a branch at its original tip, compare it to the first parent of the merge and port the required differences with fresh tests. There is no file change to reverse in these six merges.

|Merge|Original|Current implementation and proof|
|---|---|---|
|4eeb2de55f|0766587f69|34a2320825 stops excessive nesting immediately. Both depth cases ran in test_guard_latency.|
|87955e7a55|82b5f5a1e1|67ea068108 and 103b617097 retain backlog recovery and keep the checkout when preflight fails. LaneRecovery and RecoverPastBacklog passed.|
|7edf4339c5|479e2c650c|e501208656, 350f21abb7 and e0643b6d06 cover three concurrent stale checks, avoid repeats and keep the live path. StaleCheckStart passed.|
|9740db9db2|46a7436b73|479442f93b verifies bookkeeping in linked worktrees, including the hardlink guard. All ten T8614LaneBookkeeping cases passed.|
|7e065e7787|e275a86558|c6095ac506 and bd57b13b61 require a private smoke receipt. They reject local policy edits and avoid replay. The old native dependency is absent from the current hook. test_hook_last_good passed.|
|fbdca9a539|fa8ed45440|8b8756099b and a7b055cdde keep postmerge checks tied to configured authority. test_pm_behind_checks, test_behind_gate_coverage and test_train_live passed.|

Three other changes were ported with additional checks. 3562a93ee9 covers e7a2556de0, 0ac2c9b674 covers 05aa430688 and 5ef2835ee4 covers 09edbdcd4c. Their original branches still require full range review. No ancestry credit is assigned to a partial port.

## December 16 UTC · Ports and outstanding history through f8acca1d7d

513 original branch refs remain outside this checkpoint. 218 were occupied at the snapshot. The following reviews recovered behavior without treating a whole history as landed.

|Retained tip|What was checked|Disposition|
|---|---|---|
|0f3c1b6df4|Four commits. Replayed all seven original test methods against f8acca1d7d in an isolated copy, comparing method syntax before invocation.|Six passed. One expects a computed command to be accepted where the current guard refuses. Keep the refusal and the original tip. 359b3d965a and ecdf51e66f cover script handling and proof omissions.|
|89738d0a99|Ten commits with checks for skill size, offline signatures, scoped mutation, admission and retirement.|8620e70af2 through fbee5525ca include focused ports. Preserve network restrictions and leave the remaining remote-model path out.|
|963061fa29|Five commits covering environment checks, landing, recovery and process scope.|cc49ea8dc0, d8c4385d50 and 484ce4db5a cover tested behavior. A new systemd scope could change inherited limits and process identity. Keep the existing launch path.|
|93d4449f24|44 unique commits. The output feature needed private session ownership and a measured fallback.|fd4e9cc902, 8e2f547e19, c8d075da4c and 198cadbd84 cover local reads and bounded compression. No cross-session search or new default was adopted.|
|46ff198e38 and 14cae3283a|Prior parsing and state-write checks.|02135ccec3 and 8f1ddd6c56 adapt them to current parsing and guard paths. Preserve original ownership.|
|3a411ba7a2|Saved duplicate fixture from T-3034. Its message explicitly reserves the work as a backup. Its visual assertions refer to an earlier renderer.|Keep the backup. The current modern dashboard uses the subsequent kit implementation.|
|799a5475ed|Occupied history with 34 unique commits.|Keep reader restrictions intact. 8ed02fc13c detaches only exact tool-free prompts. No general Bash fallback was enabled.|

## December 16 UTC · Seven superseded histories through 9b01d18225

Each chain was checked for extra parents, occupied aliases and scope. These seven merges record reviewed ancestry without a file delta. The original 20 commits are excluded from the 60 new implementation and test changes. Remaining original branch refs outside the integrated tree number 506, including 218 attached and 288 unattached.

|Original tip|Merge|Decision and verification|
|---|---|---|
|9672af911d|b9a48d2ffd|T-11077 deferred imports are present in 55ef80b7f2 and 04b36107bd. RuneSelfgateLoadLazily verifies the current import paths.|
|4e0efb2df0|0425dc4b3f|T-3360 command routing, poll loops, doctor coverage and the stricter invalid-command denial are in bd62f2d9e4 and successors. Hooks.Ablate and the doctor feature assertion passed.|
|a933f938e9|df93628d47|T-7797 carries the sweep and in-pool escalation to 65a8b368a0 and 1879181760. HollowDeadEnd and ResumeYieldPool verify the actual reading and route.|
|8e1c6870cd|8bf83e0342|T-9569 is covered by 8e79ca96df and 5d9c69386b. The reaper assertion is already present. LockHold and BusyLock exercise scan, mark and retry. 25de8b0719 caps immediate retries.|
|418d6a01df|d3953d8b61|T-7466 notices and ownership tests landed via 6695147fbd and 5957b7688f. Keep current one-relay, operator block and ownership rules. No unconditional escalations or editing closed work.|
|371ac1f0ec|ab5625543f|T-5534 batching was superseded by gated grouping and the later live policy. 2798a90379 tests FIFO at a cap of two and holds a changed tip. All 18 express tests passed in the agent's isolated run.|
|63ce15e506|9b01d18225|T-11711 identity check recovered in 1be1c7dbb8, concurrent preservation in 5f20ad920c. Keep current examples and ranking. RankWords, Suggest, CardOffers, CardsLine and Portable passed 34 checks. Exchange verifies the snapshot.|

**Intentionally separate.** fbcd1f6a6c keeps a stale prior builder brief after an oversize refusal. Current BriefOversizeRefused requires it to disappear. bdebe6c39b changes explicitly scoped tests into standing rules when paths are absent. DeclaredScopeIsNoRule exercises the later policy, including project shadowing. 33abeb5d37 broadens timeouts across older test fixtures. The harness now scales many calls and current throughput investigation measures process start cost first. f2dc28e094 estimates past recall using files discovered after completion. c87549e358 instead binds the actual suggestion at brief time. Keep all these refs for comparison.

## December 16 UTC · Through c865bf0f37

Five unoccupied tips containing seven historical commits were compared with current behavior, then merged without file changes. Each merge preserved the exact first-parent tree. The T-12481 prerequisite merge was also reproduced from its two already integrated parents and the tree matched exactly. No old ref moved. To revisit one implementation, create a comparison branch from the source tip, review the differences against the current file and port the wanted behavior with its tests. Reverting a tree-identical merge would restore no source.

|Source|Merge|Reason to retain the current implementation|
|---|---|---|
|660e9b6dd2|8c2b638f3d|The Big tasks panel from 4b89cef742 already limits display to twelve trees and forty children with empty states and both layouts. Covered by test_board.Collect, Bigs, BigsPanel, Model and Layout.|
|be8277490a|b494e604a7|151c4c24f5 and 5ba820b65d implement the signal floor and stacking through the current typed API. test_levels covers closed scores, ties, exact integers, invalid units and depth. Keep the shipped scoring rules over the older common-scenario API.|
|b7c7c32051|8809d40226|f2a6e27461 seeds one comparison brief without grants. 1bcb9c63d7 and 23fac9476d isolate the model sample. 16b45a4c27 and af0777db59 require landing evidence. Verified local shadow, local and builder parity, proving data, site rendering and desktop/phone layout in both themes.|
|4d20e7547c|913777a976|8b7e0d99eb and 99b70f5e91 preserve stronger merge proof and count rerun CPU from existing records. SettleSuiteEvidence, SuiteEvidenceCpu, PmMergeRecWindow, PostMergeProof and StaleSupersede passed. Keep strict ancestry and narrowed-command exclusions.|
|433a4f110c|0be7f88117|5e0b580162 requires the exact planned metric. 340a0a358b and 2d01a2b8a0 cover the host proof and deferred record. Keep the closure record in place of a mutable timestamp. Commitments, PromiseText and RoundFiveWorkflow passed.|

501 original refs remain. 218 are attached to worktrees and 283 are unoccupied or aliases. Among the retained differences, the old skill router would eagerly load renamed paths, a proposed cross-lane shortcut would accept unrelated proof, and old approval rules could match redacted command text. None of these were restored.

## December 16 UTC · Four reviewed tips through 49e6cf8e7e

The four merges below preserved their first-parent trees. Changed behavior was ported and tested separately. Checked the full side chains, including merge parents already in the build, changed paths and occupancy. Four tips account for 29 original commits and six local branch names. No branch was deleted or rewritten.

|Source|Merge|Resolution and checks|
|---|---|---|
|474d5230c9|a906bed1f1|T-6646, eight commits. Keep synchronized rules and five evals from ed154dc160. Recovered the guarded choice in 4bddabcca6 and checked both autonomy modes, the report shape and the Stop hook. The combined run passed 290 tests.|
|3957aaafd6|1b934a8a4b|T-7912, two commits. 30877f158e already integrated session-bound lease cleanup. Keep the actual paused task set and builder-tagged and person-held leases across handoff. LeaseDropsWithFocus and Claims passed.|
|f5330ee305|81868cd55f|T-5004, nine commits, two names. 9f84571ace and 3646062178 restore events and per-train timing, including fast paths, while keeping the indexed ledger. e736f96a17 adds the publication ordering assertion and changelog. 25 targeted checks passed.|
|b962fff2e8|49e6cf8e7e|T-5012, ten commits, two names. Keep ef3349d693 training, 7e73deb908 holdout reporting, current tier scale and registered commands. f896d7079a and 8ea64da897 restore optional raw input and resolve the unseen-word bias. 58 Steward checks passed.|

495 original refs remain outside this build. 218 have a worktree and 277 are free or aliases. Partial recoveries from 0bc8ea1613, fd2aa2ea08, 3bd1658ebf and the T-9049 branch do not establish complete equivalence. Keep those tips separate. Retain the refusal that removes stale oversized briefs and the existing independent review and proof gates.

## December 16 UTC · Seven branch names through f888f740cf

All 22 commits from the three agent branches in this batch are integrated. The following six historical merges account for 15 earlier commits, including five merge commits. First-parent trees stayed identical at each reconciliation. No historical task status or approval was imported.

|Source|Resolution|Evidence|
|---|---|---|
|84a2bc1a33|58082cc442|T-10473 annotated a hold that does no landing. The explanation already exists in fastmerge at 1b8bf0c22d. The landing path logs its actual fast-forward. The related prefetch audit was fixed separately in af9509c1a5.|
|0e33987ecd|42174c2bd8|T-9204 sits behind 10f80c4429 and 08dbcaa7e7. Current PlanWorkers covers free-slot ordering, escalation, scoped planning, ignored verification commands, stale tasks and local cost. Preserve current kill and retry bounds.|
|01ba48a1da|9ca9a8dd03|T-5376 uses the narrower local-or-owned filter. 5e9a7d8b42 recovers the real night CLI path. Four profile checks passed without network.|
|db8c74c2ce|f81612ee19|T-5008 review tests match the current test file byte for byte. Nine passed. Keep the current cut and end-of-options checks, CLI and map.|
|e971a90687|45fd07c937|T-5015 moved into 1346fc7652 with inactive-work handling at 29bf2e8fab. The current implementation retains the 20-row default, median and deviation estimates, and bounded history. StewardStall passed.|
|e385c3b475 and b755826c24|f888f740cf|T-5607's merge and its side branch contain identical added and removed lines against their respective bases. Keep fd1a5dabd5 and T-8449's question support and 1,200-character limit. 4500257b86 also limits file probes to eight and skips handled paths. PromptOutline passed.|

The remaining 488 original names represent 480 distinct tips. Of these, 217 tips have 218 occupied checkouts. Preserve these and untouched historical work. a6c7404418 had useful missing close behavior but conflicts with preserving someone's interrupted edits and fresh verification. The selected ports are e4fa0d98f9, c9def88d98 and f7d0733d39. Do not reintroduce automatic aborts of uncertain trees. Similarly bb63f3a35f contributed opt-in diagnostics without restoring an alarm that could interrupt pending state writes. T-6149, T-6309, T-7665, T-5604, T-5121 and T-3311 have partial or narrower recoveries. No wholesale merge is implied.

## December 16 UTC · Branch identities through 72f1a4f599

The comparison at 4243f62952 after three reconciliations found 485 outstanding original names, 477 distinct commits and no unknown comparisons. The three active repair branches integrated afterward. Each reconciliation below preserved its first-parent tree. Source commits remain accessible by ID.

|Source|Reconciliation|Current implementation and check|
|---|---|---|
|ff78f70630|2502836ab8|Both parents of T-5851 were integrated. Retain 67ea068108 and 103b617097 with independent subagent pause handling. LaneRecovery, RecoverPastBacklog, BriefBacklogCaps and held Haiku coverage passed.|
|cac13dee81|e67bb8341e|T-5562 reserves pending launches. Retain 15f3cb54ed and e9dd6d280c with the current route gates. Budget, usage-age and subagent hook tests passed.|
|5a6911bebb|4243f62952|T-11018 base split is present at b792085496 with current fallback imports. Keep time, rules and state lookups on core for dependency overrides. Layer, mirrored source and rules name checks passed.|

Of 477 tips, 464 conflict (208 occupied), 12 merge cleanly (eight occupied) and one occupied tip adds nothing. The four clean unoccupied tips were checked individually. Three contain competing DRAFTED-AHEAD.md changes (0bccab3424, 30f7ae75ef and 9a2b641701). The fourth, 42f5e9230c, would add model calls to the daily inbox pass. Retain local stale-capture review and original requests. Targeted timer, retry and dry-run checks passed.

Among 204 branch-linked records, 76 have later edits, 43 share a commit or have a name mismatch, 42 overlap other edits, 34 lack the recorded start in their history, eight have no committed change and one lacks its branch. This yields 162 for review, 42 for rework and zero recommended closures. The new shared-tip check at 4d27705a1c prevents two names for one change from earning duplicate recommendations. Never infer proof from the clean-merge count.

Keep 799a5475ed, c7c26ef54c, cc1d743235, 605e15b750, 9349205a72, 20678c0592 and 963061fa29 separate. The new ports preserve existing access, process ownership, review and spending limits. The historical behavior differs.

## December 16 UTC · Review through 55f9b0ee6f

Nine local history merges account for eleven of the 485 outstanding names. Each kept its exact first-parent tree. All source tips were unoccupied, their refs preserved and the unique parent sets inspected. Leave the nine draft proposals, the additional clean but divergent work and the occupied no-change checkout alone. A matching diff cannot certify task completion.

|Old tip|Local merge|Why the current implementation stays|
|---|---|---|
|ead4f826f1 including d1a292b346 and cb1228688e|c6ee47fd43|T-4913 skill and tests match 6b94bdc4f1 byte for byte.|
|6bf0ecc384|63a9848a9d|T-5838 retains 2bf970b570 and 6df487a90f with bounded busy-log expansion.|
|a4d95c112f|0ed0ee653c|T-3857 retains dfbe9c6823, b28f8cd7d5 and 1a4982fe1d with current skill routing.|
|19844f312d|37b84faa9c|T-3280 retains c9f5a448ff with isolated imports. The first group passed 46 show-it, route, cost and race checks.|
|f51c1fa47c|7b1d623a0e|T-2981 matches a0e28a502c by changed lines except for the expanded strict-reader list. Ward module and tests match a8ccc08bd9 exactly.|
|d4b5e92977|7c618773fb|T-5838 committed conflict markers in spawn.py. f500581224 already uses core namespaces. Keep 6df487a90f and the current rename checks. Ward, spawn, rename, recovery, cache and fork checks passed together, 238 tests.|
|761ff611ef|b4721c08af|T-5022 retains the shim and all 29 helper and test definitions, plus line ranges, stale citations and safe marks through ce2dc031f8. All 33 fold checks passed.|
|a85df0db81|c6a3d12d19|T-5043 implementation matches 9df81d2020, with the tuple and integer case from ce6917e8cc. Keep cb40e74b7d and ebaf1a8e62. Level cache and command guards passed 36 tests.|
|ffcca3d18a|ec08bd53ac|T-5001 implementation and tests match 11f979cdc5. Preserve 7c7f121015 and 6596665f03. T-8741 lock refusal shipped separately at 99d9bf2c42 with 53 passing tests.|

The T-5686 pair 995426d582 and ece8a62c92 carries 2,709 changed mirror files. All 17 test methods survive, with stronger redaction at e45928ed1f, 41bd3f2687 and 5e6f46f056. Keep them outside the build pending review of that history. T-14393 fe601198b7 contributed the restricted scratch Git port at fcbbe2b444. Keep unrelated changes separate.
