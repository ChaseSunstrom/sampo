---
id: T-8688
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:54:56Z
updated: 2026-11-30T06:55:04Z
asked: verbatim
batched_in: T-8689
---
# Intake batches its own related new items at once under full autonomy
## Raw request
> FEATURE: Intake batches its own related new items at once under full autonomy
>   413 re-reviews were paid for separate lanes that shared a footprint; intake runs relate (cli.py:394, T-0383) only when it creates 3 or more items, detached and once a day, and relate stores mention edges without making batches; sampo batch --suggest --apply is run by hand.
>   Cause: related new work becomes separate lanes before anything groups it, so each pays its own lead turns and review.
>   Fix: when autonomy is full, intake runs related_groups over the items it just created plus open unbatched ones sharing their footprint, and batches each group of 2 or more that shares a lease path; the summary line names each new host; standard autonomy only prints the suggestion.
>   Overlaps: T-0670 (batch --suggest), T-0383.
>   DONE-WHEN: an intake of 4 items, 3 sharing a file, makes one host for the 3 under full autonomy and none under standard :: python3 plugin/tests/run.py test_batch test_relate
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This is round 2 of brainstorm T-8623 (ideas: research/brainstorm-20261130-004221/ideas.md and research/brainstorm-20261130-004456, the huge-batch lens). Round 1 is filed as T-8661..T-8669 in hosts T-8670..T-8673. The items below are the round-2 gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29): builder done to on trunk median 42.6 h, p90 179 h; one-shot 34.6% (234 of 676 lane tasks); 17,344 round-2+ findings; subagents 44,395 calls at 55k each (2,437.7M tokens). They join two batches, huge batch throughput (the first three) and one-shot quality round 2 (the rest), each built in parallel lanes and landed in one train. Fix the class, not the instance.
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
- 2026-11-30T06:54:56Z created
- 2026-11-30T06:55:04Z batched into T-8689
## Follow-ups captured
