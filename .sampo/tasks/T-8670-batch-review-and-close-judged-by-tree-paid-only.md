---
id: T-8670
type: FIX
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-8332]
source: user
created: 2026-11-30T06:40:23Z
updated: 2026-12-03T12:52:07Z
asked: derived
batch: [T-8611, T-8604, T-8617, T-8633]
inferred_deps: [T-6149, T-6187, T-6353, T-6576, T-6722]
inferred_why: T-6149: named in its request; T-6187: named in its request; T-6353: named in its request; T-6576: named in its request; T-6722: named in its request
---
# Batch: review and close judged by tree, paid only when it can change the outcome
## Raw request
> T-8611: FIX: Closes stop failing on paperwork: audits judged by tree, close fields and the CHANGELOG line drafted by the pilot, self-docs scoped to the task
>   "audits predate the lane tip" 876 events; "no close fields" land retries 586 (T-6966 87, T-6705 87, T-6716 87); missing at finish: changelog 216, lesson 189, why_not_caught 186, red_green 138, MASTER.md skill line 36.
>   Cause: train.py:6482-6500 compares audit times with the last commit, so a trunk merge voids the audits; hooks._close_fields (hooks.py:10535) silently drops input without a (T-NNNN); train.py:6043 _DRAFTABLE omits CHANGELOG; doctor.py:2114 check_self_docs is trunk-wide.
>   Fix: audit freshness by tree diff, ignoring trunk-merge commits; the pilot drafts the close fields and the CHANGELOG line at accept; _close_fields says what it dropped; self-docs checks only the task's own diff.
>   Overlaps: T-6743 T-6187 T-6722 T-7908 T-7334.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a lane whose only new commit is a trunk merge keeps its audits, and a land closes it with drafted fields :: python3 plugin/tests/run.py test_train test_close_gates
> T-8604: FIX: Review severity contract: LOW findings never become tasks, the verdict follows blocking findings only, and deferred MEDIUMs fold into one follow-up per file
>   320 "Review findings left on T-N" briefs since 2026-11-22 (282 captured, 36 planned); LOW is 65% of 23,386 findings (maintainer/LOW 4,340, intent/LOW 3,409, edge/LOW 3,209); about 17% of LOW is noise.
>   Cause: auditrun.py:250 sets "changes needed" from the header, while lanepilot.blocking() (lanepilot.py:859) keeps only MEDIUM+; a LOW-only lens goes _defer_rest (lanepilot.py:2251) to _file_deferred (lanepilot.py:2273).
>   Fix: LOW never files a task; the verdict is derived from blocking findings only; deferred MEDIUMs are deduped, skeptic-checked and folded into one follow-up per file; triage the 320 existing briefs (drop LOW-only ones, merge the rest per file).
>   Overlaps: T-6576 T-6191 T-6843 T-6353 T-8325 T-6764 T-6868 T-6885 T-7138 T-7740.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a LOW-only lens files no task and asks for no changes, and the 320 briefs are triaged :: python3 plugin/tests/run.py test_lanepilot test_audit_run
> T-8617: FIX: Pilot outcomes are classed right: "not awaiting a merge" and "changes needed after N rounds" are states, not exceptions that spend tries
>   "not awaiting a merge" counted as an exception 106 times on 57 tasks (lanepilot.py:425; tries at lanepilot.py:2131-2157 and train.py:4608-4611); "changes needed after N fix rounds" as an exception about 260 times on 40+ tasks (T-6149 reached 18 rounds); not yet split by cause: pilot_retry_spent 434, resume_capped 106, lane_stop conflict 166 and refused 118, lane_train_red 95; the guard refusing .sampo/archive 19 times on one task.
>   Fix: a typed outcome per pilot end (waiting, parked, needs a human, failed) with tries spent only on failures; a fix-round cap that hands over to escalation; split the unanalysed events by cause and fold their fixes here.
>   Members: T-8332 T-6220. Overlaps: T-6512 T-6883 T-6576 T-7740 T-6353.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a lane that is still running is not retried as an exception :: python3 plugin/tests/run.py test_lanepilot
> T-8633: FIX: Zero-cost review pre-flight: a pilot pays for no review it could have skipped, pins the tip through every lens batch, and always writes how the run ended and what it cost
>   Tip moved mid-review 49 runs, USD 34.16; "not awaiting a merge" decided after paying 107 runs, USD 18.98; runs with no pilot_done at all 183, USD 72.33 (one run on T-5970 cost USD 23.46); no verdict / no JSON answer 44 runs, USD 13.35. Waiting-bucket spend kept going after T-6966's fix landed (2026-11-26 22:50Z): 778 runs, USD 192.02 after vs 223 runs, USD 125.68 before.
>   Cause: lanepilot.py:413-425 checks reviewed_tip and the stamp, then is_big, and only then lanes.awaiting_merge; the tip is read once (lanepilot.py:2566 notices the move after the spend); pilot_done is written only at pilotsig.py:414, so a crash or kill leaves no outcome and no USD; "no JSON answer" (pilotsig.py:346, mapped at lanepilot.py:2820) goes to a paid repair.
>   Fix: one pre-flight before any paid child that runs every free check (waiting, awaiting, contract, settle, tip already reviewed); re-read the tip before each lens batch and stop at the first move; write a pilot_aborted row in a finally with the reason and the USD spent so far; a per-run USD cap; a no-JSON answer gets one cheap parse retry, never a full re-review.
>   Overlaps: T-6966 T-7047 T-6846 T-8617.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: a pilot whose lane is not awaiting, or whose tip moves between lens batches, spends nothing more and writes pilot_aborted with its USD; a killed run still leaves an outcome row :: python3 plugin/tests/run.py test_lanepilot test_pilotsig
## Interpretation
Reading 1: do T-8611, T-8604, T-8617, T-8633 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8670. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8611: a lane whose only new commit is a trunk merge keeps its audits, and a land closes it with drafted fields — verify with `python3 plugin/tests/run.py test_train test_close_gates`
- [ ] T-8604: a LOW-only lens files no task and asks for no changes, and the 320 briefs are triaged — verify with `python3 plugin/tests/run.py test_lanepilot test_audit_run`
- [ ] T-8617: a lane that is still running is not retried as an exception — verify with `python3 plugin/tests/run.py test_lanepilot`
- [ ] T-8633: a pilot whose lane is not awaiting, or whose tip moves between lens batches, spends nothing more and writes pilot_aborted with its USD; a killed run still leaves an outcome row — verify with `python3 plugin/tests/run.py test_lanepilot test_pilotsig`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-8611: Closes stop failing on paperwork: audits judged by tree, close fields and the CHANGELOG…  <- CURRENT
2. [ ] T-8604: Review severity contract: LOW findings never become tasks, the verdict follows blocking…
3. [ ] T-8617: Pilot outcomes are classed right: "not awaiting a merge" and "changes needed after N…
4. [ ] T-8633: Zero-cost review pre-flight: a pilot pays for no review it could have skipped, pins the…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T06:40:23Z created
- 2026-12-03T12:52:07Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
