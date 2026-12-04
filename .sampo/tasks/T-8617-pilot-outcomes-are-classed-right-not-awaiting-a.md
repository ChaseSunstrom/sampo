---
id: T-8617
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: [T-8332]
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-11-30T06:40:23Z
asked: verbatim
batched_in: T-8670
---
# Pilot outcomes are classed right: "not awaiting a merge" and "changes needed after N…
## Raw request
> FIX: Pilot outcomes are classed right: "not awaiting a merge" and "changes needed after N rounds" are states, not exceptions that spend tries
>   "not awaiting a merge" counted as an exception 106 times on 57 tasks (lanepilot.py:425; tries at lanepilot.py:2131-2157 and train.py:4608-4611); "changes needed after N fix rounds" as an exception about 260 times on 40+ tasks (T-6149 reached 18 rounds); not yet split by cause: pilot_retry_spent 434, resume_capped 106, lane_stop conflict 166 and refused 118, lane_train_red 95; the guard refusing .sampo/archive 19 times on one task.
>   Fix: a typed outcome per pilot end (waiting, parked, needs a human, failed) with tries spent only on failures; a fix-round cap that hands over to escalation; split the unanalysed events by cause and fold their fixes here.
>   Members: T-8332 T-6220. Overlaps: T-6512 T-6883 T-6576 T-7740 T-6353.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a lane that is still running is not retried as an exception :: python3 plugin/tests/run.py test_lanepilot
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T05:46:34Z created
- 2026-11-30T05:48:35Z set depends_on=['T-8332']
- 2026-11-30T05:48:56Z overlaps T-8332 (batch host of T-6883, T-7191) and T-6220 (batched in T-6843): build the outcome taxonomy on top of them; depends_on T-8332 set because batching was refused (T-8332 is a host, T-6220 already batched)
- 2026-11-30T06:05:20Z data: 1,623 of 1,859 pilot reviews end in an exception outcome; builder not returned 261, not awaiting 106 (mine 2026-11-30)
- 2026-11-30T06:40:23Z batched into T-8670
## Follow-ups captured
